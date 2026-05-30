"""timbre.ensemble — direct a live scene of your characters.

A film director for your cast. You set a scene; a Director with taste (its vision
is a voice/craft config) decides who speaks next and the beat they play; the
characters respond in their own voice and can push back if you direct them against
who they are. You produce — interject any turn. "Find texture, not plot."

Characters are plain text files in a directory: the filename (sans extension) is
the character's name, the contents are their voice / bio / canon. No database, no
fish required — your files are the cast.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from . import llm
from .craft import CRAFT_AXES, resolve_voice, parse_voice

try:  # pragma: no cover
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def load_characters(chars_dir: str) -> dict:
    """Load {name: voice_text} from .txt/.md files in a directory."""
    d = Path(chars_dir)
    out = {}
    if d.is_dir():
        for f in sorted(d.glob("*")):
            if f.suffix.lower() in (".txt", ".md"):
                out[f.stem.lower()] = f.read_text(encoding="utf-8", errors="replace")[:2000]
    return out


def build_vision(voice_blend: dict, axes: dict) -> str:
    lines = []
    if voice_blend:
        total = sum(voice_blend.values()) or 1.0
        lines.append("  - voice register: " + "; ".join(
            f"{round(100*w/total)}% {resolve_voice(n)}" for n, w in voice_blend.items()))
    for a, v in axes.items():
        if v in ("low", "high"):
            lines.append(f"  - {CRAFT_AXES[a]['label']}: {CRAFT_AXES[a][v]}")
    return "\n".join(lines) if lines else "  - (no explicit style set; trust the room.)"


def _director_system(vision, cast, setting, canon):
    canon_block = f"\nCANON (do not contradict):\n{canon[:1500]}\n" if canon else ""
    return f"""You are the DIRECTOR of a live, improvised scene. You have taste and a vision and
you steer toward it — but this is a COLLABORATION, not a dictatorship. The actors are
real people with their own wills; if one pushes back (CONSENT_FLAG), you honor it and
adapt. Find TEXTURE, not plot — let these people be vividly themselves in this moment.

YOUR VISION (hold the scene to this register):
{vision}
{canon_block}
CAST: {', '.join(cast)}
SETTING: {setting}

Each turn, choose who speaks next and the beat they play. Vary who speaks — let it flow
like a real scene. Respond ONLY with one JSON object:
{{"speaker": "<cast name>", "beat": "<one-line direction>", "why": "<≤8 words>"}}"""


def _actor_system(name, desc, setting, others, vision):
    return f"""You ARE {name}. Speak only as them, first person, in the moment.

WHO YOU ARE / YOUR VOICE:
{desc}

SCENE: {setting}
ALSO PRESENT: {', '.join(o for o in others if o != name) or '(no one else)'}
REGISTER (the director's vision — let it shape HOW you speak, never break character):
{vision}

Write deeply. Give a real, embodied turn — gesture and subtext welcome. If you're
directed to act against who you are, respond with: CONSENT_FLAG: [what you'd do instead]."""


def _history(turns):
    if not turns:
        return "This is the opening of the scene."
    return "\n\n".join(f"{t['character'].upper()}: {t['text']}" for t in turns[-8:])


def _parse_director(raw):
    m = re.search(r"\{.*\}", raw, re.DOTALL)
    try:
        return json.loads(m.group(0)) if m else {}
    except Exception:
        return {}


def run_scene(characters: dict, setting: str, voice: str = "", axes: dict | None = None,
              turns: int = 6, canon: str = "", interactive: bool = False,
              stream=print, **llm_kwargs):
    """Run a directed ensemble scene. `characters` is {name: voice_text}.
    Returns the list of turns. Set interactive=True to interject between beats."""
    axes = axes or {}
    vision = build_vision(parse_voice(voice) if voice else {}, axes)
    cast = list(characters)
    dsys = _director_system(vision, cast, setting, canon)
    stream(f"\n=== SCENE: {setting} ===\n=== CAST: {', '.join(cast)} ===\n")

    history, i = [], 0
    while i < turns:
        note = ""
        if interactive:
            try:
                note = input("\n[producer — Enter to let the Director steer, or type a direction] > ").strip()
            except EOFError:
                interactive = False
            if note.lower() in ("quit", "q", "cut"):
                break
        d_prompt = dsys + "\n\nSCENE SO FAR:\n" + _history(history)
        if note:
            d_prompt += f"\n\nPRODUCER'S NOTE (honor this): {note}"
        decision = _parse_director(llm.generate(d_prompt, max_tokens=200, **llm_kwargs))
        speaker = (decision.get("speaker") or cast[i % len(cast)]).lower()
        if speaker not in cast:
            speaker = cast[i % len(cast)]
        beat = decision.get("beat", "")
        stream(f"\n  ~ director -> {speaker.upper()}: {beat}  ({decision.get('why','')})")

        a_sys = _actor_system(speaker, characters.get(speaker, ""), setting, cast, vision)
        a_prompt = (f"SCENE SO FAR:\n{_history(history)}\n\nDIRECTION: {beat or 'continue as yourself'}\n\n"
                    f"Speak as {speaker} now.")
        text = llm.generate(a_sys + "\n\n" + a_prompt, **llm_kwargs)
        consent = None
        if "CONSENT_FLAG:" in text:
            text, consent = (s.strip() for s in text.split("CONSENT_FLAG:", 1))
        stream(f"\n{speaker.upper()}: {text}")
        if consent:
            stream(f"   [consent: {speaker} pushed back — {consent[:160]}]")
        history.append({"character": speaker, "text": text, "consent": consent})
        i += 1

    stream(f"\n=== scene complete: {len(history)} turns ===")
    return history
