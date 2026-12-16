import subprocess
import sys
from pathlib import Path

# Usage: python ar682/runEvidence.py <story> <sourceFile> <testName>
# Example: python ar682/runEvidence.py md1 drivers/age.py Age

TECHNIQUES = {
    "spec": "ar682/test/blackbox/specBased/test{name}Spec.py",
    "random": "ar682/test/blackbox/randomBased/test{name}Random.py",
    "branch": "ar682/test/whitebox/branchBased/test{name}Branches.py",
    "symbolic": "ar682/test/whitebox/symbolic/test{name}Symbolic.py",
    "concolic": "ar682/test/whitebox/concolic/test{name}Concolic.py",
}


def run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout + result.stderr


def main():
    story, source, name = sys.argv[1], sys.argv[2], sys.argv[3]
    outDir = Path("evidence/ar682") / story
    outDir.mkdir(parents=True, exist_ok=True)

    for technique, pattern in TECHNIQUES.items():
        testFile = pattern.format(name=name)

        testOutput = run([
            sys.executable, "-m", "coverage", "run", "--branch",
            "--include=" + source, "-m", "unittest", "-v", testFile,
        ])
        coverageOutput = run([sys.executable, "-m", "coverage", "report", "-m"])

        (outDir / (technique + "Tests.txt")).write_text(testOutput, encoding="utf-8")
        (outDir / (technique + "Coverage.txt")).write_text(coverageOutput, encoding="utf-8")

        print(technique.ljust(9), coverageOutput.strip().splitlines()[-1])


if __name__ == "__main__":
    main()
