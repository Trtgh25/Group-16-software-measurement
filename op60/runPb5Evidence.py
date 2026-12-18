import re
import subprocess
import sys
from pathlib import Path


projectDir = Path(__file__).resolve().parent.parent
evidenceDir = projectDir / "evidence" / "op60" / "pb5"
evidenceDir.mkdir(parents=True, exist_ok=True)

suites = [
    ("spec", "op60/test/blackbox/specBased"),
    ("branch", "op60/test/whitebox/branchBased"),
    ("random", "op60/test/blackbox/randomBased"),
    ("symbolic", "op60/test/whitebox/symbolic"),
    ("concolic", "op60/test/whitebox/concolic")
]


def runCommand(args, outputFile):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "coverage"] + args,
        cwd=projectDir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    outputFile.write_text(result.stdout, encoding="utf-8")

    if result.returncode != 0:
        print(result.stdout)
        raise RuntimeError(
            f"Command failed. Check {outputFile.name}."
        )

    return result.stdout


for suiteName, suiteFolder in suites:
    dataFile = ".coverage.pb5" + suiteName
    testFile = evidenceDir / (suiteName + "Tests.txt")
    reportFile = evidenceDir / (suiteName + "Coverage.txt")

    testOutput = runCommand(
        [
            "run",
            "--branch",
            "--source=pricing",
            "--data-file=" + dataFile,
            "-m",
            "unittest",
            "discover",
            "-s",
            suiteFolder,
            "-p",
            "test*.py",
            "-v"
        ],
        testFile
    )

    if "cancellation" not in testOutput.lower():
        raise RuntimeError(
            f"Cancellation tests were not discovered for {suiteName}."
        )

    if not re.search(r"Ran ([1-9]\d*) tests?\b", testOutput):
        raise RuntimeError(
            f"No test execution count found for {suiteName}."
        )

    reportOutput = runCommand(
        [
            "report",
            "--data-file=" + dataFile,
            "-m"
        ],
        reportFile
    )

    print(f"{suiteName}: PASS")
    print(reportOutput)