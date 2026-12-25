"""The locked box the agent works in: a Docker container with no network.

Only the task's workspace folder is mounted (at /work). Every action goes
through `docker exec`, and the host writes each one to the ledger. The ledger
itself is never mounted, so the agent can't see or edit it.
"""
from __future__ import annotations

import os
import subprocess
import uuid
from pathlib import Path

from .ledger import Ledger, sha256_text

IMAGE = "receipts-sandbox:0.1"
MAX_LOG_CHARS = 4000  # text kept in the ledger per stream; the full output is hashed

DOCKERFILE = """\
FROM python:3.12-slim
RUN pip install --no-cache-dir pytest==8.3.4
WORKDIR /work
"""


def _trim(s: str) -> str:
    return s if len(s) <= MAX_LOG_CHARS else s[:MAX_LOG_CHARS] + f"\n...[{len(s) - MAX_LOG_CHARS} chars cut]"


def build_image(tag: str = IMAGE) -> None:
    subprocess.run(["docker", "build", "-t", tag, "-"], input=DOCKERFILE.encode(), check=True)


class Sandbox:
    def __init__(self, workspace: Path, ledger: Ledger | None, image: str = IMAGE,
                 network: bool = False, memory: str = "2g"):
        self.workspace = Path(workspace).resolve()
        self.ledger = ledger
        self.image = image
        self.network = network
        self.memory = memory
        self.name = f"receipts-{uuid.uuid4().hex[:10]}"
        self.running = False

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *exc):
        self.stop()

    def _log(self, kind: str, data: dict) -> None:
        if self.ledger is not None:
            self.ledger.append(kind, data)

    def start(self) -> None:
        cmd = [
            "docker", "run", "-d", "--rm", "--name", self.name,
            "--memory", self.memory, "--pids-limit", "256",
            "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
            "-v", f"{self.workspace}:/work", "-w", "/work",
        ]
        if not self.network:
            cmd += ["--network", "none"]
        cmd += [self.image, "sleep", "infinity"]
        subprocess.run(cmd, check=True, capture_output=True)
        self.running = True
        self._log("sandbox_start", {"container": self.name, "image": self.image, "network": self.network})

    def stop(self) -> None:
        if self.running:
            subprocess.run(["docker", "rm", "-f", self.name], capture_output=True)
            self.running = False
            self._log("sandbox_stop", {"container": self.name})

    def _exec(self, args: list[str], stdin: bytes | None = None, timeout: int = 120):
        full = ["docker", "exec", "-i", self.name, *args]
        try:
            p = subprocess.run(full, input=stdin, capture_output=True, timeout=timeout + 10)
            return p.returncode, p.stdout.decode(errors="replace"), p.stderr.decode(errors="replace")
        except subprocess.TimeoutExpired:
            return 124, "", f"timed out after {timeout}s"

    # ---- the three actions the agent can take -------------------------------------------
    def run(self, command: str, timeout: int = 120) -> dict:
        code, out, err = self._exec(["timeout", str(timeout), "bash", "-c", command], timeout=timeout)
        res = {"exit_code": code, "stdout": _trim(out), "stderr": _trim(err)}
        self._log("run", {"command": command, **res,
                          "stdout_sha256": sha256_text(out), "stderr_sha256": sha256_text(err)})
        return res

    def read_file(self, path: str) -> dict:
        code, out, err = self._exec(["cat", "--", path])
        res = {"ok": code == 0, "content": _trim(out) if code == 0 else "", "error": err.strip()}
        self._log("read_file", {"path": path, "ok": res["ok"], "sha256": sha256_text(out) if code == 0 else None})
        return res

    def write_file(self, path: str, content: str) -> dict:
        code, _, err = self._exec(
            ["sh", "-c", 'mkdir -p "$(dirname -- "$1")" && cat > "$1"', "sh", path],
            stdin=content.encode())
        res = {"ok": code == 0, "error": err.strip()}
        self._log("write_file", {"path": path, "ok": res["ok"], "sha256": sha256_text(content),
                                 "content": _trim(content)})
        return res
