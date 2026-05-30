"""timbre.craft — the dials and the voices.

CRAFT_AXES   the continuous craft knobs (universal to prose, not tied to any book)
LITERARY_VOICES  built-in public-author style presets
resolve_voice()  turn a voice spec into directive text — a preset name, OR a path
                 to a text file (your own author sample / character bible), OR a
                 plain label. This is how Timbre renders YOUR voices: point it at
                 a file of your prose and it learns the register from it.
"""
from __future__ import annotations

from pathlib import Path

# --- CRAFT BANK: continuous dials, each low/high directive ------------------
CRAFT_AXES = {
    "rhythm": {
        "label": "sentence rhythm",
        "low": "Clipped sentences. Short. Economical. Nobody uses more words than they must.",
        "high": "Long sentences joined by 'and' — rolling, relentless, biblical; minimal commas.",
    },
    "footnotes": {
        "label": "footnotes / digression",
        "low": "No footnotes, no digressions — stay inside the line of the story.",
        "high": "Footnotes: glorious, digressive, illuminating — sometimes truer than the main text.",
    },
    "metaphor": {
        "label": "metaphor rate",
        "low": "Plain language; let events stand without ornament.",
        "high": "Wild metaphors that somehow work — images that make the reader stop and reread.",
    },
    "hardness": {
        "label": "hardness (how it faces violence/pain)",
        "low": "Soften the hard edges; let a tender narrator flinch where it hurts.",
        "high": "Violence and pain neither glorified nor flinched from — reported plainly, like a placard.",
    },
    "tone": {
        "label": "tone (irony <-> sincerity)",
        "low": "Deadpan, wry, ironic — the joke carries the weight, heartbreak underneath it.",
        "high": "Naked sincerity — drop every defense and say the true thing plainly.",
    },
    "texture": {
        "label": "world texture",
        "low": "Spare — few objects, little scenery.",
        "high": "Catalog-precision on objects; the landscape rendered with weight, a character itself.",
    },
    "distance": {
        "label": "narrator distance",
        "low": "Intimate close-first — we live behind the eyes.",
        "high": "Omniscient and remote — observe the humans the way a naturalist observes a species.",
    },
    "wall": {
        "label": "fourth wall",
        "low": "Sealed — the story never acknowledges the reader.",
        "high": "Direct address; the narrator is self-aware about the act of telling.",
    },
    "heat": {
        "label": "heat — capture the heat, not the content",
        "low": "Keep the body and desire offstage; let heat live in restraint and implication.",
        "high": ("Render the felt heat fully — desire, the body, the charge between people, present "
                 "and plainly seen. CAPTURE THE HEAT, NOT A CATALOG OF ACTS: explicit in felt-state, "
                 "never pornographic. Revealed, not performed. The want participates in the scene's "
                 "truth rather than being staged for arousal."),
    },
}

# --- VOICE BANK: built-in literary presets (public-author registers) --------
LITERARY_VOICES = {
    "mccarthy": "Cormac McCarthy — no quotation marks, biblical cadence joined by 'and', the land as a character, violence that simply is.",
    "dfw": "David Foster Wallace — recursive sentences, hyper-precise about feeling, footnotes where the real story lives, sincerity as the hardest thing.",
    "vonnegut": "Kurt Vonnegut — short sentences, dark humor, direct address to the reader, the universe cruel and humans funny about it.",
    "pratchett": "Terry Pratchett — the joke is the point and it carries the moral weight; footnotes; tenderness that hits harder for the comedy around it.",
    "marquez": "Gabriel García Márquez — long flowing sentences, the miraculous and mundane in the same breath, time fluid, epic genealogical sweep.",
    "noir": "Hardboiled noir — clipped, cynical, the city always wet; every scene opens on weather or light; nobody says what they mean.",
    "wes-anderson": "Wes Anderson — deadpan, symmetrical, catalog-precise objects, mannered dialogue, omniscient and secretly heartbroken.",
    "attenborough": "Nature-documentary narration — warm, measured, humans observed with awe and precision like animals; kindness as a rare adaptation.",
}


def resolve_voice(source: str, max_chars: int = 1500) -> str:
    """A voice spec is one of:
      - a built-in literary preset name (e.g. 'mccarthy')
      - a path to a text file (your own prose sample / character bible) -> learned voice
      - any other string -> used as a plain voice label
    """
    if source in LITERARY_VOICES:
        return LITERARY_VOICES[source]
    p = Path(source)
    if p.exists() and p.is_file():
        sample = p.read_text(encoding="utf-8", errors="replace")[:max_chars]
        return f"the voice exemplified by this sample (match its register, diction, rhythm):\n---\n{sample}\n---"
    return f"the voice known as '{source}'"


def parse_voice(spec: str) -> dict:
    """'mccarthy' -> {mccarthy:1.0}; 'mccarthy:0.7,./me.txt:0.3' -> blended weights."""
    blend = {}
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" in part and not part[1:3] == ":\\" and not part.startswith(("http",)):
            # split on the LAST colon so Windows paths like C:\x survive
            name, _, w = part.rpartition(":")
            try:
                blend[name.strip()] = float(w)
                continue
            except ValueError:
                pass
        blend[part] = 1.0
    return blend
