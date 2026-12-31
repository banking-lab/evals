"""The helpers of the first evaluation, at the commit in BRAIN_COMMIT instead of the one tested then."""
import os
from pathlib import Path
_old = Path(__file__).resolve().parents[2] / "2026-12-31-brain-approvals/tries/lib.py"
__file__ = str(_old)
_text = _old.read_text()
_fixed = "B='a7d187a09de539e05ca3ae069caaddd373f5af24'"
assert _fixed in _text
exec(compile(_text.replace(_fixed, "B=os.environ['BRAIN_COMMIT']"), str(_old), "exec"))
