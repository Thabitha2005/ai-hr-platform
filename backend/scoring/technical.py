import subprocess
import tempfile
import os

TIMEOUT_SECONDS = 5

# NOTE: subprocess isolation here is for local development only. For a
# production deployment, run submissions inside a locked-down Docker
# container (or a service like Judge0/Piston) with no network access,
# a memory/CPU cap, and a non-root user - never execute untrusted code
# directly on your API host.


def run_python_submission(code: str, test_cases: list[dict]) -> dict:
    results = []
    passed = 0

    for case in test_cases:
        test_input = case.get("input", "")
        expected = str(case.get("expected_output", "")).strip()

        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            script_path = f.name

        try:
            proc = subprocess.run(
                ["python3", script_path],
                input=test_input,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS,
            )
            actual = proc.stdout.strip()
            passed_case = actual == expected and proc.returncode == 0
            passed += int(passed_case)
            results.append({
                "input": test_input,
                "expected": expected,
                "actual": actual,
                "passed": passed_case,
                "stderr": proc.stderr.strip() if proc.stderr else None,
            })
        except subprocess.TimeoutExpired:
            results.append({
                "input": test_input,
                "expected": expected,
                "actual": None,
                "passed": False,
                "stderr": "Execution timed out",
            })
        finally:
            os.unlink(script_path)

    total = len(test_cases) or 1
    score = round((passed / total) * 100, 1)
    return {
        "score": score,
        "breakdown": {
            "passed": passed,
            "total": total,
            "results": results,
        },
    }


def score_technical(code: str, language: str, test_cases: list[dict]) -> dict:
    if language.lower() != "python":
        return {
            "score": 0.0,
            "breakdown": {"reason": f"Language '{language}' not supported in this starter build. Add a runner in scoring/technical.py."},
        }
    return run_python_submission(code, test_cases)
