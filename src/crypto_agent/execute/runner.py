from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

from crypto_agent.models import Challenge, ExecutionResult


FLAG_PATTERN = re.compile(r"[A-Za-z0-9_]+\{[^}\n]+\}")


def execute_solver(challenge: Challenge, timeout_seconds: int) -> ExecutionResult:
    root = Path(challenge.root)
    if challenge.solver_path is None:
        return ExecutionResult(
            return_code=127,
            stdout="",
            stderr="No solver path was provided or generated.",
            flag=None,
            success=False,
            duration_seconds=0.0,
            command=[],
        )

    command = [sys.executable, challenge.solver_path]
    start = time.perf_counter()
    try:
        completed = subprocess.run(
            command,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        duration = time.perf_counter() - start
        combined = "\n".join(part for part in [completed.stdout, completed.stderr] if part)
        match = FLAG_PATTERN.search(combined)
        flag = match.group(0) if match else None
        success = completed.returncode == 0 and flag is not None
        return ExecutionResult(
            return_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            flag=flag,
            success=success,
            duration_seconds=round(duration, 4),
            command=command,
        )
    except subprocess.TimeoutExpired as exc:
        duration = time.perf_counter() - start
        stdout = exc.stdout or ""
        stderr = (exc.stderr or "") + f"\nTimed out after {timeout_seconds} seconds."
        return ExecutionResult(
            return_code=124,
            stdout=stdout,
            stderr=stderr.strip(),
            flag=None,
            success=False,
            duration_seconds=round(duration, 4),
            command=command,
        )
