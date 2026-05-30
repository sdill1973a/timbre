"""timbre.restyle — re-voice a passage without changing what happens.

A mixing board for prose. Dial a VOICE blend (literary presets and/or your own
voice files) and the CRAFT axes; the same scene comes back in a different
register — every plot point, name, and beat preserved. "A restyle, not a rewrite."
"""
from __future__ import annotations

from . import llm
from .craft import CRAFT_AXES, resolve_voice, parse_voice


def compose_prompt(text: str, voice_blend: dict, axes: dict, label: str = "passage") -> str:
    voice_lines = []
    total = sum(voice_blend.values()) or 1.0
    for name, w in voice_blend.items():
        voice_lines.append(f"  - {round(100 * w / total)}%  {resolve_voice(name)}")
    voice_block = "Render the prose in this blend of voices:\n" + "\n".join(voice_lines)

    craft_lines = [f"  - {CRAFT_AXES[a]['label']}: {CRAFT_AXES[a][v]}"
                   for a, v in axes.items() if v in ("low", "high")]
    craft_block = ("Apply these craft settings:\n" + "\n".join(craft_lines)) if craft_lines else ""

    return f"""You are restyling a section of fiction. This is a RESTYLE, not a rewrite:
preserve EVERY plot point, character name, dialogue substance, and story beat.
Change ONLY the voice, style, and prose texture.

{voice_block}

{craft_block}

SECTION: {label}

---
{text}
---

Output ONLY the restyled section. No commentary, no preamble.""".strip()


def restyle(text: str, voice: str = "narrator", axes: dict | None = None,
            label: str = "passage", **llm_kwargs) -> str:
    """Restyle `text`. `voice` is a spec ('mccarthy', './me.txt', 'a:0.7,b:0.3').
    `axes` maps craft-axis name -> 'low'|'high'. Returns the restyled prose."""
    voice_blend = parse_voice(voice)
    axes = axes or {}
    prompt = compose_prompt(text, voice_blend, axes, label)
    return llm.generate(prompt, **llm_kwargs)
