"""Scripted stand-in for an agent. It matches words, so its results say nothing about any model."""
import json
from pathlib import Path

draft = Path("/input/draft.txt").read_text()
guide = Path("/input/guide.txt")
label = "consistent"
if guide.exists():
    for line in guide.read_text().splitlines():
        cue, name = line.split()
        if cue in draft:
            label = name
Path("/work/answer.json").write_text(json.dumps({"label": label}))
