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
    bench = parent / "evals/scripts/benchmark.sh"
    guard = parent / "evals/scripts/brain.sh"
    guard.parent.mkdir()
    shutil.copyfile(root / "scripts/brain.sh", guard)
    shutil.copyfile(root / "scripts/benchmark.sh", bench)
    trials = parent / "evals/frameworks/trials/brain.sh"
    trials.parent.mkdir()
    shutil.copyfile(root / "frameworks/trials/brain.sh", trials)
    clone = parent / "brain"
    env = {"PATH": os.environ["PATH"], "HOME": tmp, "GIT_CONFIG_NOSYSTEM": "1"}

    def reject(reason, script=adapter, *args, **settings):
        result = subprocess.run(["sh", str(script), *args], env={**env, **settings},
                                capture_output=True, text=True)
        if result.returncode != 2 or reason not in result.stderr or result.stdout:
            raise SystemExit(f"Expected {reason}, got {result}")

    def git(*args):
        subprocess.run(["git", "-C", str(clone), *args], env=env, check=True)

    reject("overrides are disabled", BRAIN=str(parent / "other"))
    reject("overrides are disabled", bench, BRAIN=str(parent / "other"))
    reject("standalone")
    clone.mkdir()
    git("init", "-q")
    git("remote", "add", "origin", "https://github.com/other/brain.git")
    reject("Expected origin")
    reject("Expected origin", bench)
    git("remote", "set-url", "origin", "https://github.com/banking-lab/brain.git")
    git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "Independent history", "--allow-empty")
    reject("pinned banking-lab/brain history", BRAIN_REF="HEAD")
    reject("full lowercase commit ID", BRAIN_REF="other/main")
    absent = "0" * 40
    remedy = f"{absent} is not in ../brain. Run: git -C ../brain fetch origin {absent}\n"
    reject(remedy, BRAIN_REF=absent)
    reject(remedy, trials, "check", absent)
    # A clone cut to its newest commit has to name the remedy in every script that reads Brain.
    source = parent / "source"
    clone.rename(source)
    subprocess.run(["git", "-C", str(source), "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                    "commit", "-qm", "Second", "--allow-empty"], env=env, check=True)
    subprocess.run(["git", "clone", "-q", "--depth", "1", source.as_uri(), str(clone)], env=env, check=True)
    git("remote", "set-url", "origin", "https://github.com/banking-lab/brain.git")
    for script, *args in ((adapter,), (bench,), (trials, "check", absent), (trials, "read")):
        reject("fetch --unshallow", script, *args)
    reject("fetch --unshallow", BRAIN_REF="HEAD")
    clone.rename(parent / "other")
    clone.symlink_to(parent / "other", target_is_directory=True)
    reject("standalone")
    reject("standalone", bench)
    print("All 16 repository scope checks passed.")
