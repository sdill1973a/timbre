"""timbre.taste — the instrument learns your hand.

When you KEEP a restyle or a scene turn, Timbre records the settings you chose.
Over time, suggest_defaults() returns the dials you reach for most — so the
instrument starts where you like to start. Defaults only; you always override.

Stored as plain JSONL in a directory you choose (default: ./.timbre/kept.jsonl).
No database, no service. Yours, local, inspectable.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

DEFAULT_DIR = Path(".timbre")


def _kept_path(taste_dir=None) -> Path:
    return Path(taste_dir or DEFAULT_DIR) / "kept.jsonl"


def keep(output: str, voice: str, axes: dict, context: str = "",
         source: str = "restyle", taste_dir=None) -> dict:
    """Record a kept output + the settings that made it."""
    path = _kept_path(taste_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    rec = {"source": source, "context": context, "voice": voice,
           "axes": axes, "output": (output or "")[:4000]}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def load_kept(context=None, taste_dir=None) -> list:
    path = _kept_path(taste_dir)
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
        except Exception:
            continue
        if context is None or r.get("context") == context:
            rows.append(r)
    return rows


def suggest_defaults(context=None, taste_dir=None) -> dict:
    """Learned defaults: mode per craft axis, top voice tokens, from kept history."""
    rows = load_kept(context, taste_dir)
    if not rows:
        return {"voice": "", "axes": {}, "n": 0}
    axis_votes: dict = {}
    for r in rows:
        for a, v in (r.get("axes") or {}).items():
            axis_votes.setdefault(a, Counter())[v] += 1
    axes = {a: c.most_common(1)[0][0] for a, c in axis_votes.items()}
    vc: Counter = Counter()
    for r in rows:
        for tok in str(r.get("voice", "")).replace(",", " ").split():
            vc[tok.split(":")[0]] += 1
    voice = ",".join(n for n, _ in vc.most_common(3))
    return {"voice": voice, "axes": axes, "n": len(rows)}
