"""Run the automated API tests, starting the API automatically when needed.

Examples:
    python run_tests.py                          # all tests
    python run_tests.py --suite positive         # happy path only
    python run_tests.py --suite negative update  # negative tests from test_update_book.py
    python run_tests.py test_routing.py delete   # selected files
    python run_tests.py --base-url http://host:3000   # test an already running API
"""

import argparse
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TESTS_DIR = ROOT / "tests" / "automated"
STARTUP_TIMEOUT = 15


def parse_args():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "tests",
        nargs="*",
        help="test files to run: path, file name or short name (e.g. 'update' -> test_update_book.py)",
    )
    parser.add_argument(
        "-s", "--suite", choices=["all", "positive", "negative"], default="all",
        help="run only happy-path or only error-handling tests (default: all)",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("API_BASE_URL"),
        help="use an already running API instead of starting one (default: $API_BASE_URL)",
    )
    parser.add_argument("--report", help="HTML report path (default: test_reports/YYYYMMDD_HHMM.html)")
    parser.add_argument("--no-report", action="store_true", help="do not generate the HTML report")
    return parser.parse_intermixed_args()


def resolve_test_file(name):
    candidates = [Path(name), TESTS_DIR / name, TESTS_DIR / f"{name}.py"]
    candidates += sorted(TESTS_DIR.glob(f"test_{name}*.py"))
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    available = ", ".join(p.name for p in sorted(TESTS_DIR.glob("test_*.py")))
    sys.exit(f"Test file not found: '{name}'. Available: {available}")


def build_pytest_command(args):
    command = [sys.executable, "-m", "pytest"]
    if args.suite != "all":
        command += ["-m", args.suite]
    if args.no_report:
        command += ["-p", "no:html"]
    elif args.report:
        command += [f"--html={args.report}", "--self-contained-html"]
    command += [str(resolve_test_file(name)) for name in args.tests]
    return command


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_until_ready(base_url, process):
    deadline = time.monotonic() + STARTUP_TIMEOUT
    while time.monotonic() < deadline:
        if process.poll() is not None:
            sys.exit(f"API process exited early with code {process.returncode}")
        try:
            urllib.request.urlopen(f"{base_url}/books", timeout=1).close()
            return
        except (urllib.error.URLError, OSError):
            time.sleep(0.2)
    process.terminate()
    sys.exit(f"API did not become ready within {STARTUP_TIMEOUT}s at {base_url}")


@contextmanager
def running_api(base_url):
    if base_url:
        yield base_url
        return

    node = shutil.which("node")
    if not node:
        sys.exit("Node.js not found. Install it, or pass --base-url of a running API.")

    port = free_port()
    url = f"http://localhost:{port}"
    process = subprocess.Popen(
        [node, "server.js"],
        cwd=ROOT,
        env={**os.environ, "PORT": str(port)},
        stdout=subprocess.DEVNULL,
    )
    try:
        wait_until_ready(url, process)
        print(f"Started API at {url}")
        yield url
    finally:
        process.terminate()
        process.wait(timeout=5)


def main():
    args = parse_args()
    command = build_pytest_command(args)

    try:
        import pytest  # noqa: F401
    except ImportError:
        sys.exit("pytest not installed. Run: pip install -r requirements.txt")

    with running_api(args.base_url) as base_url:
        print("Running:", " ".join(command))
        result = subprocess.run(command, cwd=ROOT, env={**os.environ, "API_BASE_URL": base_url})
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
