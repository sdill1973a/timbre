# Timbre

**A voice instrument for fiction.** Restyle your prose through any voice, direct a
living ensemble of your characters, and watch it learn your hand.

Timbre is three tools that share one idea — that *voice* is a thing you should be
able to **dial**, not just hope for:

1. **Restyle** — hand it a passage; it hands the same scene back in a different
   voice. Same plot, same names, same beats. Only the *sound* changes. Dial the
   voice (literary masters, or your own prose samples) and the craft (sentence
   rhythm, irony↔sincerity, metaphor, heat…).
2. **Direct** — set a scene; a Director *with taste* decides who speaks next and
   the beat they play, while your characters speak in their own voices — and push
   back if you direct them against who they are. You produce.
3. **Evolve** — keep the takes you like; Timbre learns the dials you reach for and
   starts there next time.

It's not a "rewrite my book" button. It's an instrument for **finding voice and
texture**, with you holding the controls.

---

## Install

```bash
pip install -e .          # from a clone
# or: pip install timbre  (once published)
```

Set your model (any one provider):

```bash
export TIMBRE_PROVIDER=anthropic        # or: openai
export ANTHROPIC_API_KEY=sk-...         # or: OPENAI_API_KEY=...
# optional: export TIMBRE_MODEL=claude-sonnet-4-6
```

Timbre is model-agnostic — it talks to whatever you configure. No hosted service.

---

## Quickstart

### Restyle a passage

```bash
timbre restyle --infile scene.txt --voice mccarthy --rhythm high --hardness high
```

Blend voices, including **your own** (point at a file of your prose):

```bash
timbre restyle --infile scene.txt --voice "mccarthy:0.6,./my_voice.txt:0.4" --tone high
```

List the built-in literary voices:

```bash
timbre voices
```

### Direct an ensemble scene

Put one text file per character in a folder — filename is the name, contents are
their voice / bio / canon:

```
cast/
  rosa.txt
  doyle.txt
```

```bash
timbre direct --characters-dir ./cast \
  --setting "A diner at 2am, the last two customers, neither willing to leave first" \
  --voice noir --tone low --turns 6
```

Add `--interactive` to produce live — interject between the Director's beats.
Add `--canon path.md` to give the scene a fence it must not contradict.

### Let it learn your hand

```bash
timbre restyle --infile scene.txt --voice mccarthy --hardness high --keep   # record a take you like
timbre suggest                                                              # see learned defaults
timbre restyle --infile scene2.txt --learned                                # start from your taste
```

---

## The craft dials

| dial | low ↔ high |
|---|---|
| `rhythm` | clipped ↔ rolling |
| `footnotes` | none ↔ all-the-way-down |
| `metaphor` | plain ↔ wild |
| `hardness` | flinch ↔ flat-stare at violence |
| `tone` | ironic ↔ naked-sincere |
| `texture` | sparse ↔ catalog-dense |
| `distance` | intimate-first ↔ omniscient-remote |
| `wall` | sealed ↔ direct-address |
| `heat` | restrained ↔ explicit |

### On the heat dial — *capture the heat, not the content*

Fiction with real people in it has bodies, desire, sex when the story calls for
it. The `heat` dial gives Timbre full range — but the line it holds is **explicit,
not pornographic**: it renders the *felt heat* (want, the body, the charge between
people), **revealed and present**, rather than a catalog of acts staged for
arousal. Heat as part of the scene's truth. You set how far it goes, scene by scene.

---

## How voices work

A voice spec is any of:

- a **built-in literary preset** — `mccarthy`, `dfw`, `vonnegut`, `pratchett`,
  `marquez`, `noir`, `wes-anderson`, `attenborough`
- a **path to a text file** — your own prose sample, or a character bible. Timbre
  reads the register straight off the page. *This is how you make it sound like you.*
- a **blend** — `"mccarthy:0.7,./me.txt:0.3"`

The same mechanism powers the Director's vision and each character's voice.

---

## Library API

```python
from timbre import restyle, run_scene, load_characters, suggest_defaults

out = restyle(open("scene.txt").read(), voice="mccarthy:0.6,./me.txt:0.4",
              axes={"rhythm": "high", "hardness": "high"})

cast = load_characters("./cast")
run_scene(cast, setting="A diner at 2am...", voice="noir", axes={"tone": "low"}, turns=6)
```

---

## Design notes

- **Restyle, not rewrite.** Every prompt instructs the model to preserve plot,
  names, dialogue substance, and beats — only voice and texture change.
- **Collaboration, not dictation.** Directed characters can refuse a beat
  (`CONSENT_FLAG`) when it contradicts who they are; the Director adapts.
- **Find texture, not plot.** The ensemble is for discovering how your people
  *are* in a moment — not for advancing the story. You keep the lines that land.
- **Yours and local.** Kept takes live in `./.timbre/kept.jsonl` — plain,
  inspectable, no service.

## License

MIT. See [LICENSE](LICENSE).

---

*Timbre is the quality that lets you tell two voices apart. That's the whole idea.*
