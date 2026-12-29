.PHONY: setup check skill controls

setup:
	uv sync --project frameworks/nvidia --locked --python 3.13
	uv sync --project frameworks/inspect --locked --python 3.13

check: skill controls

skill:
	sh frameworks/nvidia/check.sh

controls:
	frameworks/inspect/.venv/bin/python frameworks/inspect/review.py
