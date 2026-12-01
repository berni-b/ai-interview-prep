#!/usr/bin/env python3
"""Run public or sealed tests for a practice scenario.

Public runs print normal pytest output. Sealed runs print only passed and
failed counts. Test names and assertion text would tell the candidate which
hidden case failed, so the sealed path turns pytest's terminal reporter off
and discards whatever else pytest writes.

Each scenario directory is placed on PYTHONPATH for that run only. Tests
import the scenario modules (`retry`, `flags`, and so on) as top-level
modules. A shared pytest cache is not used: the cache provider is disabled
so one scenario cannot reuse collected results from another, and so the
tree does not grow a `.pytest_cache` directory.
"""

from __future__ import annotations

import argparse
import io
import os
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = REPO_ROOT / "scenarios"
SEALED = REPO_ROOT / "sealed"


@dataclass(frozen=True)
class Scenario:
    """One practice ticket.

    `ticket` is the spoiler-free one-liner shown by the list command. The
    answer key lives in keys/ and is intentionally not loaded here.
    """

    id: str
    difficulty: str
    ticket: str


# Order is the practice order: the easy set first, then interview difficulty.
# 3 of 10 are easy, which is the 30% / 70% split.
SCENARIOS_CATALOG: tuple[Scenario, ...] = (
    Scenario(
        "retry_backoff",
        "easy",
        "A call configured for three attempts stops after two.",
    ),
    Scenario(
        "csv_totals",
        "easy",
        "The monthly export total is short by the last account.",
    ),
    Scenario(
        "access_window",
        "easy",
        "A badge scan at the exact end of a shift is denied.",
    ),
    Scenario(
        "cursor_pagination",
        "interview",
        "A feed page skips posts that share a timestamp with the cursor.",
    ),
    Scenario(
        "idempotency_key",
        "interview",
        "Retrying a charge after a timeout never produces a payment.",
    ),
    Scenario(
        "rate_window",
        "interview",
        "A client gets an extra request on the next window boundary.",
    ),
    Scenario(
        "webhook_signature",
        "interview",
        "Valid partner webhooks are rejected, and a stale one is accepted.",
    ),
    Scenario(
        "job_lease",
        "interview",
        "A job vanishes after a worker that lost its lease reports success.",
    ),
    Scenario(
        "flag_rollout",
        "interview",
        "The same user sees a flag in one process and not in another.",
    ),
    Scenario(
        "invoice_proration",
        "interview",
        "A mid-day plan change bills that calendar day at the old price.",
    ),
)

CATALOG = {scenario.id: scenario for scenario in SCENARIOS_CATALOG}


class _CountPlugin:
    """Count call-phase results without printing them.

    Setup and collection failures never reach the call phase. They are
    recorded separately and folded into the failed count so a broken import
    cannot look like a clean sealed run.
    """

    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0
        self.errors = 0

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if report.when == "call":
            if report.passed:
                self.passed += 1
            elif report.failed:
                self.failed += 1
            return
        if report.failed:
            self.errors += 1

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.failed:
            self.errors += 1


def _scenario_env(scenario_dir: Path) -> dict[str, str]:
    """Environment for a child process that imports one scenario.

    SCENARIO_ROOT lets a test load a module whose filename would shadow the
    standard library (job_lease's queue.py). PYTHONPATH is that same
    directory, ahead of any inherited path, so `import flags` resolves to
    the scenario under test.
    """

    env = os.environ.copy()
    env["SCENARIO_ROOT"] = str(scenario_dir)
    inherited = env.get("PYTHONPATH")
    env["PYTHONPATH"] = (
        str(scenario_dir) if not inherited else str(scenario_dir) + os.pathsep + inherited
    )
    return env


def list_scenarios() -> int:
    """Print every scenario id, its difficulty, and the one-line ticket."""

    for scenario in SCENARIOS_CATALOG:
        print(f"{scenario.id:<20} {scenario.difficulty:<10} {scenario.ticket}")
    return 0


def run_public(scenario_id: str) -> int:
    """Run the visible pytest suite with normal output. Returns pytest's code."""

    scenario_dir = SCENARIOS / scenario_id
    tests = scenario_dir / "tests"
    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(tests),
            "-p",
            "no:cacheprovider",
            "--tb=short",
        ],
        cwd=REPO_ROOT,
        env=_scenario_env(scenario_dir),
        check=False,
    )
    return completed.returncode


def run_sealed(scenario_id: str) -> int:
    """Run hidden tests and print only passed and failed counts.

    The terminal reporter is unregistered and both stdout and stderr are
    redirected. Either layer on its own can miss a line: pytest writes the
    failure summary through the reporter, and some errors go straight to
    stderr. The candidate-facing contract is the two count lines.
    """

    scenario_dir = SCENARIOS / scenario_id
    sealed_dir = SEALED / scenario_id
    plugin = _CountPlugin()
    previous_path = sys.path.copy()
    previous_pythonpath = os.environ.get("PYTHONPATH")
    previous_root = os.environ.get("SCENARIO_ROOT")
    sys.path.insert(0, str(scenario_dir))
    os.environ["SCENARIO_ROOT"] = str(scenario_dir)
    os.environ["PYTHONPATH"] = str(scenario_dir)
    captured = io.StringIO()
    try:
        with redirect_stdout(captured), redirect_stderr(captured):
            exit_code = pytest.main(
                [
                    str(sealed_dir),
                    # The terminal plugin owns --tb and -q, and it is also
                    # what prints node ids and assertion text. Disabling it
                    # is the seal. Do not pass its flags here: pytest treats
                    # them as unrecognized and exits before any test runs.
                    "-p",
                    "no:terminal",
                    "-p",
                    "no:cacheprovider",
                    # Ignore addopts from pyproject so a future verbose flag
                    # cannot leak names into this run.
                    "-o",
                    "addopts=",
                ],
                plugins=[plugin],
            )
    finally:
        sys.path[:] = previous_path
        _restore_env("PYTHONPATH", previous_pythonpath)
        _restore_env("SCENARIO_ROOT", previous_root)

    failed = plugin.failed + plugin.errors
    # A collection error can fail the process before any test is counted.
    if plugin.passed == 0 and failed == 0 and exit_code != 0:
        failed = 1
    print(f"passed {plugin.passed}")
    print(f"failed {failed}")
    if failed:
        return 1
    return 0 if exit_code in (0, 1) else exit_code


def _restore_env(name: str, previous: str | None) -> None:
    if previous is None:
        os.environ.pop(name, None)
    else:
        os.environ[name] = previous


def _require_known(scenario_id: str) -> int | None:
    if scenario_id in CATALOG and (SCENARIOS / scenario_id).is_dir():
        return None
    print(f"unknown scenario: {scenario_id}", file=sys.stderr)
    print("Run with no arguments to list scenarios.", file=sys.stderr)
    return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run public or sealed tests for a practice scenario."
    )
    parser.add_argument(
        "scenario",
        nargs="?",
        help="Scenario id. Omit it, and leave off --all, to list scenarios.",
    )
    parser.add_argument(
        "--sealed",
        action="store_true",
        help="Run hidden tests and print only passed and failed counts.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run every scenario. Used to check the starter-code expectations.",
    )
    args = parser.parse_args(argv)

    if args.all:
        codes: list[int] = []
        for scenario in SCENARIOS_CATALOG:
            label = "sealed" if args.sealed else "public"
            # Flush before the child pytest process writes to the same stream.
            # Otherwise the header stays in the block buffer and shows up
            # after that child's output.
            print(f"== {scenario.id} {label}", flush=True)
            if args.sealed:
                # Fresh process per scenario so an imported module from one
                # ticket cannot satisfy an import in the next.
                codes.append(_sealed_subprocess(scenario.id))
            else:
                codes.append(run_public(scenario.id))
        return 0 if all(code == 0 for code in codes) else 1

    if args.scenario is None:
        return list_scenarios()

    usage = _require_known(args.scenario)
    if usage is not None:
        return usage
    if args.sealed:
        return run_sealed(args.scenario)
    return run_public(args.scenario)


def _sealed_subprocess(scenario_id: str) -> int:
    """Re-enter this script for one sealed suite.

    `--all --sealed` would otherwise collect every hidden suite inside one
    interpreter. Scenario modules share no package prefix, so a leftover
    import could mask a failure. A child process also keeps this parent's
    stdout limited to the child's two count lines.
    """

    completed = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), scenario_id, "--sealed"],
        cwd=REPO_ROOT,
        check=False,
    )
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main())
