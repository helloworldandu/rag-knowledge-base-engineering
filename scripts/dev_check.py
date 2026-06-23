import ast
import subprocess
import sys
from pathlib import Path

from scripts._bootstrap import PROJECT_ROOT


def check_python_syntax() -> None:
    for path in PROJECT_ROOT.rglob("*.py"):
        if any(part in {".venv", "venv", "__pycache__"} for part in path.parts):
            continue
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def run_pytest() -> int:
    result = subprocess.run(
        [sys.executable, "-m", "pytest"],
        cwd=PROJECT_ROOT,
        check=False,
    )
    return result.returncode


def main() -> int:
    print("check: python syntax")
    check_python_syntax()
    print("check: pytest")
    return run_pytest()


if __name__ == "__main__":
    raise SystemExit(main())
