# Timbre examples

A generic two-hander to try the engine on (no setup, your own API key required).

**Restyle the scene** through a literary voice + dials:

```bash
timbre restyle --infile examples/scene.txt --voice noir --tone low --distance low
timbre restyle --infile examples/scene.txt --voice marquez --rhythm high --metaphor high
```

**Direct the ensemble** — Rosa and Doyle, 2am, neither willing to leave first:

```bash
timbre direct --characters-dir examples/cast \
  --setting "A diner at 2am, the last two customers, neither willing to leave first" \
  --voice noir --tone low --turns 6
```

Swap `examples/cast/*.txt` for your own characters — filename is the name,
contents are their voice. Point `--voice` at a file of your own prose to render
in *your* register.
