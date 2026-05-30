"""Timbre — a voice instrument for fiction.

Restyle prose through any voice, direct a living ensemble of your characters,
and watch it learn your hand.

    from timbre import restyle, run_scene, suggest_defaults

CLI:  timbre restyle ... | timbre direct ... | timbre suggest | timbre voices
"""
from .restyle import restyle, compose_prompt
from .ensemble import run_scene, load_characters
from .taste import keep, suggest_defaults, load_kept
from .craft import CRAFT_AXES, LITERARY_VOICES, resolve_voice, parse_voice

__version__ = "0.1.0"
__all__ = [
    "restyle", "compose_prompt", "run_scene", "load_characters",
    "keep", "suggest_defaults", "load_kept",
    "CRAFT_AXES", "LITERARY_VOICES", "resolve_voice", "parse_voice",
]
