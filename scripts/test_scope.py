"""Verify target selection without loading a real skill or requiring the brain."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    parent = Path(tmp)
    adapter = parent / "evals/frameworks/nvidia/check.sh"
    adapter.parent.mkdir(parents=True)
    shutil.copyfile(root / "frameworks/nvidia/check.sh", adapter)
    guard = parent / "evals/scripts/brain.sh"
    guard.parent.mkdir()
    shutil.copyfile(root / "scripts/brain.sh", guard)
    clone = parent / "brain"
    env = {"PATH": os.environ["PATH"], "HOME": tmp, "GIT_CONFIG_NOSYSTEM": "1"}

    def reject(reason, **settings):
        result = subprocess.run(["sh", str(adapter)], env={**env, **settings},
                                capture_output=True, text=True)
        if result.returncode != 2 or reason not in result.stderr or result.stdout:
            raise SystemExit(f"Expected {reason}, got {result}")

    def git(*args):
        subprocess.run(["git", "-C", str(clone), *args], env=env, check=True)

    reject("overrides are disabled", BRAIN=str(parent / "other"))
    reject("standalone")
    clone.mkdir()
    git("init", "-q")
    git("remote", "add", "origin", "https://github.com/other/brain.git")
    reject("Expected origin")
    git("remote", "set-url", "origin", "https://github.com/banking-lab/brain.git")
    git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "Independent history", "--allow-empty")
    reject("pinned banking-lab/brain history", BRAIN_REF="HEAD")
    reject("full lowercase commit ID", BRAIN_REF="other/main")
    clone.rename(parent / "other")
    clone.symlink_to(parent / "other", target_is_directory=True)
    reject("standalone")
    print("All six repository scope checks passed.")
