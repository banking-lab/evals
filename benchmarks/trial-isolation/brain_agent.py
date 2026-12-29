"""Scripted stand-in for an agent. It runs the draft checker of whichever Brain it was given."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy

with redirect_stdout(StringIO()) as output:
    runpy.run_path("/input/brain/scripts/review.py")["draft_questions"](Path("/input/draft.txt"))
label = "flagged" if "Lifecycle review:" in output.getvalue() else "silent"
Path("/work/answer.json").write_text(json.dumps({"label": label}))
