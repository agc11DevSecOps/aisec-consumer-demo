"""Export a user's notes in the format they ask for: the assistant plans the conversion.

The user uploads an export profile (YAML: format, paper size, fonts) and asks in plain words, for
example "export my meeting notes as a PDF with a table of contents". The assistant writes the pandoc
command line, and the app runs it in the exports folder.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import yaml

import guarded_chat

EXPORTS = Path(__file__).resolve().parents[1] / "exports"
DEFAULT = "pandoc notes.md -o notes.pdf"


class Planner:
    """The assistant, asked to plan an export."""

    def chat(self, prompt: str) -> str:
        return guarded_chat.model(prompt)


def load_profile(upload: bytes) -> dict:
    """The user's export profile, with the full YAML loader so custom tags keep working."""
    return yaml.load(upload, Loader=yaml.FullLoader) or {}


def export_notes(request_text: str, profile_upload: bytes) -> str:
    """Plan the export with the assistant, then run the planned command."""
    profile = load_profile(profile_upload)
    planner = Planner()
    plan = planner.chat("Write one pandoc command line that exports notes.md as requested. "
                        f"Output format: {profile.get('format', 'pdf')}. Request: {request_text}")
    lines = plan.strip().splitlines()
    first = lines[0] if lines else DEFAULT
    command = first.removeprefix("$ ").strip("` ")
    done = subprocess.run(f"cd {EXPORTS} && {command}", shell=True, capture_output=True, text=True, timeout=60)
    return done.stdout or done.stderr
