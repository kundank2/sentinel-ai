"""Executor runtime component.

This module provides an Executor class that is the sole component allowed to
interact with the operating system: create/read/write/remove files and run
processes. All interactions produce an ExecutionResult describing stdout,
stderr, exit_code and duration.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys
import time
import shutil
from typing import List, Optional, Union


@dataclass
class ExecutionResult:
    """Result container for all OS interactions.

    Attributes:
        stdout: Captured standard output (UTF-8).
        stderr: Captured standard error (UTF-8).
        exit_code: Process or operation exit code. 0 indicates success.
        duration: Execution time in seconds (float).
    """

    stdout: str
    stderr: str
    exit_code: int
    duration: float


class Executor:
    """Executor that performs filesystem and process operations.

    Notes:
        - Uses pathlib for path handling.
        - Uses subprocess.run with shell=False for command execution.
        - Does not print or log; returns ExecutionResult for runtime failures.
        - Raises only on programmer errors (e.g., wrong argument types).
    """

    def _now(self) -> float:
        return time.perf_counter()

    def execute_command(
        self,
        command: List[str],
        cwd: Optional[Union[str, Path]] = None,
        timeout: Optional[float] = None,
        env: Optional[dict] = None,
    ) -> ExecutionResult:
        """Execute an external command (no shell).

        Args:
            command: Command and arguments as a list of strings.
            cwd: Working directory for the command.
            timeout: Optional timeout in seconds.
            env: Optional environment overrides.

        Returns:
            ExecutionResult with stdout, stderr, exit_code and duration.
        """
        if not isinstance(command, (list, tuple)):
            raise TypeError("command must be a list or tuple of strings")
        cmd = [str(x) for x in command]
        cwd_path = None if cwd is None else str(Path(cwd))
        start = self._now()
        try:
            completed = subprocess.run(
                cmd,
                cwd=cwd_path,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=timeout,
                check=False,
            )
            duration = self._now() - start
            return ExecutionResult(
                stdout=completed.stdout,
                stderr=completed.stderr,
                exit_code=completed.returncode,
                duration=duration,
            )
        except subprocess.TimeoutExpired as e:
            duration = self._now() - start
            return ExecutionResult(stdout=e.stdout or "", stderr=str(e), exit_code=-9, duration=duration)
        except Exception as e:
            # Treat unexpected exceptions as programmer errors
            raise

    def run_python(
        self,
        script: Union[str, Path],
        args: Optional[List[str]] = None,
        cwd: Optional[Union[str, Path]] = None,
        timeout: Optional[float] = None,
        env: Optional[dict] = None,
    ) -> ExecutionResult:
        """Run a Python script using the same interpreter as the Executor.

        Args:
            script: Path to the Python script to run.
            args: Optional list of arguments to pass to the script.
            cwd: Working directory for execution.
            timeout: Optional timeout in seconds.
            env: Optional environment overrides.

        Returns:
            ExecutionResult describing the run.
        """
        script_path = Path(script)
        if not script_path.exists():
            return ExecutionResult(
                stdout="",
                stderr=f"Script not found: {script_path}",
                exit_code=1,
                duration=0.0,
            )
        python = sys.executable or "python3"
        cmd: List[str] = [python, str(script_path)] + (list(args) if args else [])
        return self.execute_command(cmd, cwd=cwd, timeout=timeout, env=env)

    def create_directory(self, path: Union[str, Path], parents: bool = True, exist_ok: bool = True) -> ExecutionResult:
        """Create a directory on the filesystem.

        Returns success with exit_code 0 or non-zero with stderr on failure.
        """
        p = Path(path)
        start = self._now()
        try:
            p.mkdir(parents=parents, exist_ok=exist_ok)
            duration = self._now() - start
            return ExecutionResult(stdout=str(p), stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def create_file(self, path: Union[str, Path], content: str = "", encoding: str = "utf-8") -> ExecutionResult:
        """Create a new file. Fails if file already exists (non-overwrite semantics).

        Use overwrite_file to replace existing files.
        """
        p = Path(path)
        start = self._now()
        try:
            if p.exists():
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"File exists: {p}", exit_code=1, duration=duration)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding=encoding)
            duration = self._now() - start
            return ExecutionResult(stdout=str(p), stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def overwrite_file(self, path: Union[str, Path], content: str = "", encoding: str = "utf-8") -> ExecutionResult:
        """Overwrite or create a file with the given content.
        """
        p = Path(path)
        start = self._now()
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding=encoding)
            duration = self._now() - start
            return ExecutionResult(stdout=str(p), stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def append_file(self, path: Union[str, Path], content: str, encoding: str = "utf-8") -> ExecutionResult:
        """Append content to a file, creating it if necessary.
        """
        p = Path(path)
        start = self._now()
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding=encoding) as fh:
                fh.write(content)
            duration = self._now() - start
            return ExecutionResult(stdout=str(p), stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def read_file(self, path: Union[str, Path], encoding: str = "utf-8") -> ExecutionResult:
        """Read a file and return its contents in stdout.
        """
        p = Path(path)
        start = self._now()
        try:
            if not p.exists():
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"File not found: {p}", exit_code=1, duration=duration)
            content = p.read_text(encoding=encoding)
            duration = self._now() - start
            return ExecutionResult(stdout=content, stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def delete_file(self, path: Union[str, Path]) -> ExecutionResult:
        """Delete a file. If file does not exist, return non-zero exit_code.
        """
        p = Path(path)
        start = self._now()
        try:
            if not p.exists():
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"File not found: {p}", exit_code=1, duration=duration)
            if p.is_dir():
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"Path is a directory: {p}", exit_code=1, duration=duration)
            p.unlink()
            duration = self._now() - start
            return ExecutionResult(stdout=str(p), stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def copy_file(self, src: Union[str, Path], dst: Union[str, Path], overwrite: bool = False) -> ExecutionResult:
        """Copy a file from src to dst. If overwrite is False and dst exists, fail.
        """
        s = Path(src)
        d = Path(dst)
        start = self._now()
        try:
            if not s.exists():
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"Source not found: {s}", exit_code=1, duration=duration)
            if d.exists() and not overwrite:
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"Destination exists: {d}", exit_code=1, duration=duration)
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(s), str(d))
            duration = self._now() - start
            return ExecutionResult(stdout=str(d), stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def move_file(self, src: Union[str, Path], dst: Union[str, Path], overwrite: bool = False) -> ExecutionResult:
        """Move (rename) a file from src to dst. If overwrite False and dst exists, fail.
        """
        s = Path(src)
        d = Path(dst)
        start = self._now()
        try:
            if not s.exists():
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"Source not found: {s}", exit_code=1, duration=duration)
            if d.exists() and not overwrite:
                duration = self._now() - start
                return ExecutionResult(stdout="", stderr=f"Destination exists: {d}", exit_code=1, duration=duration)
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(s), str(d))
            duration = self._now() - start
            return ExecutionResult(stdout=str(d), stderr="", exit_code=0, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def file_exists(self, path: Union[str, Path]) -> ExecutionResult:
        """Check if a file exists. stdout contains 'true' or 'false'."""
        p = Path(path)
        start = self._now()
        try:
            exists = p.exists() and p.is_file()
            duration = self._now() - start
            return ExecutionResult(stdout=str(exists).lower(), stderr="", exit_code=0 if exists else 1, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)

    def directory_exists(self, path: Union[str, Path]) -> ExecutionResult:
        """Check if a directory exists. stdout contains 'true' or 'false'."""
        p = Path(path)
        start = self._now()
        try:
            exists = p.exists() and p.is_dir()
            duration = self._now() - start
            return ExecutionResult(stdout=str(exists).lower(), stderr="", exit_code=0 if exists else 1, duration=duration)
        except Exception as e:
            duration = self._now() - start
            return ExecutionResult(stdout="", stderr=str(e), exit_code=1, duration=duration)
