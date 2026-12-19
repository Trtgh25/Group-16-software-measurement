import subprocess
import sys
from pathlib import Path

# Usage: python kb513/runEvidence.py <story> <sourceFile> <testName>
# Example: python kb513/runEvidence.py vf1 fleet/register_vehicle.py RegisterVehicle
# Exits with code 1 if any test fails or coverage cannot be measured.

TECHNIQUES = {
    "spec": "kb513/test/blackbox/specBased/test{name}Spec.py",
    "random": "kb513/test/blackbox/randomBased/test{name}Random.py",
    "branch": "kb513/test/whitebox/branchBased/test{name}Branches.py",
    "symbolic": "kb513/test/whitebox/symbolic/test{name}Symbolic.py",
    "concolic": "kb513/test/whitebox/concolic/test{name}Concolic.py",
}


def run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def main():
    if len(sys.argv) != 4:
        print("Usage: python kb513/runEvidence.py <story> <sourceFile> <testName>")
        sys.exit(2)

    story, source, name = sys.argv[1], sys.argv[2], sys.argv[3]
    outDir = Path("evidence/kb513") / story
    outDir.mkdir(parents=True, exist_ok=True)

    failed = []

    for technique, pattern in TECHNIQUES.items():
        testFile = pattern.format(name=name)

        if not Path(testFile).is_file():
            print(technique.ljust(9), "FAIL  missing test file", testFile)
            failed.append(technique)
            continue

        testCode, testOutput = run([
            sys.executable, "-m", "coverage", "run", "--branch",
            "--include=" + source, "-m", "unittest", "-v", testFile,
        ])
        reportCode, coverageOutput = run([sys.executable, "-m", "coverage", "report", "-m"])

        status = "PASS" if testCode == 0 else "FAIL"
        testOutput += "\nExit code: " + str(testCode) + " (" + status + ")\n"

        (outDir / (technique + "Tests.txt")).write_text(testOutput, encoding="utf-8")
        (outDir / (technique + "Coverage.txt")).write_text(coverageOutput, encoding="utf-8")

        if testCode != 0:
            failed.append(technique)
        if reportCode != 0:
            print(technique.ljust(9), "FAIL  coverage report error")
            if technique not in failed:
                failed.append(technique)
            continue

        print(technique.ljust(9), status.ljust(5), coverageOutput.strip().splitlines()[-1])

    if failed:
        print("\nFAILED:", ", ".join(failed), "- see evidence/kb513/" + story + "/")
        sys.exit(1)

    print("\nAll 5 techniques passed.")


if __name__ == "__main__":
    main()
