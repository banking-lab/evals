.PHONY: setup check skill controls

setup:
	uv sync --project frameworks/nvidia --locked --python 3.13
	uv sync --project frameworks/inspect --locked --python 3.13

check: docs scope skill controls

skill:
	sh frameworks/nvidia/check.sh

controls:
	frameworks/inspect/.venv/bin/python frameworks/inspect/review.py

.PHONY: docs challenge

docs:
	python3 scripts/check_docs.py
	python3 -B scripts/check_upstream.py

challenge:
	frameworks/inspect/.venv/bin/python scripts/test_controls.py
	python3 -B scripts/test_drafts.py
	python3 -B scripts/test_upstream.py
	python3 -B scripts/test_findings.py

.PHONY: scope
scope:
	python3 scripts/test_scope.py

.PHONY: benchmark candidate
benchmark:
	sh scripts/benchmark.sh

candidate:
	sh scripts/benchmark.sh candidate

.PHONY: trial-image trials
trial-image:
	image=$$(python3 -c 'import json; print(json.load(open("benchmarks/trial-isolation/plan.json"))["image"])') && \
	{ docker image inspect "$$image" >/dev/null 2>&1 || docker pull --quiet "$$image"; }

trials: trial-image
	python3 scripts/test_trials.py

.PHONY: pilot
pilot: trial-image
	python3 scripts/test_pilot.py

.PHONY: claude live
claude:
	cd frameworks/claude && npm ci --no-audit --no-fund

live: trial-image claude
	python3 scripts/test_live.py
