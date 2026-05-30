"""timbre.cli — command line for Timbre."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .craft import CRAFT_AXES, LITERARY_VOICES
from .restyle import restyle as _restyle_fn
from . import ensemble as _ensemble
from . import taste as _taste


def _add_axis_flags(p):
    for a in CRAFT_AXES:
        p.add_argument(f"--{a}", choices=["low", "high"], default=None, help=CRAFT_AXES[a]["label"])


def _axes_from(args):
    return {a: getattr(args, a) for a in CRAFT_AXES if getattr(args, a)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="timbre", description="A voice instrument for fiction.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("restyle", help="re-voice a passage (plot unchanged)")
    src = r.add_mutually_exclusive_group(required=True)
    src.add_argument("--infile")
    src.add_argument("--text")
    r.add_argument("--voice", default="narrator",
                   help="preset, file path, or blend e.g. 'mccarthy:0.7,./me.txt:0.3'")
    r.add_argument("--label", default="passage")
    r.add_argument("--learned", action="store_true", help="seed unset dials from kept history")
    r.add_argument("--keep", action="store_true", help="record this output + its settings")
    r.add_argument("--context", default="")
    _add_axis_flags(r)

    d = sub.add_parser("direct", help="direct a live ensemble scene")
    d.add_argument("--characters-dir", required=True, help="dir of <name>.txt voice/bio files")
    d.add_argument("--setting", required=True)
    d.add_argument("--voice", default="", help="the Director's vision register")
    d.add_argument("--turns", type=int, default=6)
    d.add_argument("--canon", default="", help="optional canon file the scene must not contradict")
    d.add_argument("--interactive", action="store_true")
    _add_axis_flags(d)

    s = sub.add_parser("suggest", help="show learned defaults from kept history")
    s.add_argument("--context", default=None)

    sub.add_parser("voices", help="list built-in literary voice presets")

    args = ap.parse_args(argv)

    if args.cmd == "voices":
        for k, v in LITERARY_VOICES.items():
            print(f"  {k:14} {v}")
        return 0

    if args.cmd == "suggest":
        import json
        print(json.dumps(_taste.suggest_defaults(args.context), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "restyle":
        text = Path(args.infile).read_text(encoding="utf-8") if args.infile else args.text
        axes = _axes_from(args)
        voice = args.voice
        if args.learned:
            learned = _taste.suggest_defaults(args.context)
            if (not voice or voice == "narrator") and learned["voice"]:
                voice = learned["voice"]
            for a, v in learned["axes"].items():
                axes.setdefault(a, v)
            print(f"[learned from {learned['n']} kept] voice={voice} axes={axes}", file=sys.stderr)
        out = _restyle_fn(text.strip(), voice=voice, axes=axes, label=args.label)
        print(out)
        if args.keep:
            _taste.keep(out, voice, axes, context=args.context or args.label, source="restyle")
            print(f"[kept] -> {_taste._kept_path()} ({len(_taste.load_kept())} total)", file=sys.stderr)
        return 0

    if args.cmd == "direct":
        chars = _ensemble.load_characters(args.characters_dir)
        if not chars:
            print(f"[error] no character files in {args.characters_dir}", file=sys.stderr)
            return 1
        canon = Path(args.canon).read_text(encoding="utf-8") if args.canon else ""
        _ensemble.run_scene(chars, args.setting, voice=args.voice, axes=_axes_from(args),
                            turns=args.turns, canon=canon, interactive=args.interactive)
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
