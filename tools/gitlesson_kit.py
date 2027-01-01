"""Helpers for lesson 065 (Git). The check runs the student's git commands in a temporary folder."""
import os
import shlex
import subprocess
from pathlib import Path


def env_for(home):
    """An environment that ignores the student's own Git settings, so every computer behaves the same."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_AUTHOR_NAME": "Student", "GIT_AUTHOR_EMAIL": "student@example.com",
                "GIT_COMMITTER_NAME": "Student", "GIT_COMMITTER_EMAIL": "student@example.com",
                "GIT_EDITOR": "true", "GIT_MERGE_AUTOEDIT": "no"})
    return env


class Repo:
    def __init__(self, folder):
        self.folder = Path(folder) / "practice"
        self.folder.mkdir()
        self.env = env_for(folder)

    def write(self, name, text):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, name):
        return (self.folder / name).read_text(encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.folder, env=self.env, capture_output=True, text=True)

    def out(self, *args):
        return self.git(*args).stdout.strip()

    def run(self, command, may_fail=False):
        """Run ONE command that the student wrote. It must start with the word git."""
        parts = shlex.split(command)
        assert parts and parts[0] == "git", f"Each command must start with git. You wrote: {command!r}"
        done = self.git(*parts[1:])
        if done.returncode != 0 and not may_fail:
            message = (done.stderr or done.stdout).strip().splitlines()
            raise AssertionError(f"Git refused this command: {command}\n  Git says: {message[0] if message else 'no message'}")
        return done
