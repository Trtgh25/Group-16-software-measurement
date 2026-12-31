import sys
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
import json


groups = {
    "boundary": "blackbox.boundary_value",
    "category": "blackbox.category_partition",
    "equivalence": "blackbox.equivalence_partitioning",
    "random": "blackbox.random_testing",
    "condition": "whitebox.condition_testing",
    "symbolic": "whitebox.symbolic",
    "concolic": "whitebox.concolic",
}


def generate(story):
    folder = Path("evidence") / "weaj1" / story
    folder.mkdir(parents=True, exist_ok=True)

    modules = {
        name: [f"weaj1.test.{path}.test_{story}"]
        for name, path in groups.items()
    }

    modules["combined"] = [names[0] for names in modules.values()]

    for name, names in modules.items():
        tests = folder / f"{name}Tests.txt"
        report = folder / f"{name}Coverage.txt"
        report.unlink(missing_ok=True)

        with TemporaryDirectory() as temp:
            data = f"--data-file={Path(temp) / 'coverage'}"
            cmd = [sys.executable, "-m", "coverage"]

            # Run tests with branch coverage enabled
            run = subprocess.run(
                cmd + ["run", "--branch", data,
                       "-m", "unittest", "-v"] + names,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )

            # Save test results
            tests.write_text(run.stdout, encoding="utf-8")

            if run.returncode or "Ran 0 tests" in run.stdout:
                raise SystemExit(f"Check {tests}")

            # Generate and save coverage report
            summary = subprocess.check_output(
                cmd + ["report", data, "-m", "bookings/booking.py"],
                text=True
            )

            if story == "bk3":
                raw = subprocess.check_output(
                    cmd + ["json", data, "-o", "-", "bookings/booking.py"],
                    text=True
                )

                file = next(iter(json.loads(raw)["files"].values()))
                method = "BookingManager.check_booking_clash"
                stats = file["functions"][method]["summary"]

                summary += (
                    f"\n{method}\n"
                    f"Statements: {stats['covered_lines']}/{stats['num_statements']}\n"
                    f"Branches: {stats['covered_branches']}/{stats['num_branches']}\n"
                    f"Coverage: {stats['percent_covered']:.2f}%\n"
                )
            report.write_text(summary, encoding="utf-8")
            print(name, run.stdout.strip().splitlines()[-1])

    print(summary)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {
        f"bk{i}" for i in range(1, 10)
    }:
        raise SystemExit("Usage: python -m weaj1.run_evidence bk1")

    generate(sys.argv[1])