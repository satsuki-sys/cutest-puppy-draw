# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/satsuki-sys/cutest-puppy-draw/rank.svg)](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/satsuki-sys/cutest-puppy-draw/reward.svg)](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws one cute puppy image with code, for the
[Draw the Cutest Puppy](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
competition on [make.fun](https://make.fun/r/27qytqes).

## How it works

`main.py` is pure Python 3 standard library — no dependencies, no
network. It rasterises the puppy (ellipses, rotated ellipses,
polygons, gradients, soft blends) into a 1024×1024 canvas and writes
a PNG with a hand-rolled encoder (`zlib` + `struct`).

```sh
python3 main.py   # writes /output/entry.png
```

## The picture

A golden-cream puppy sitting front-on against a warm peachy sky:
huge glossy eyes with sparkles, floppy brown ears, a tan patch around
one eye, rosy cheeks, a little red collar with a gold heart tag, tiny
front paws, a wagging tail, floating hearts and a bone. Built to make
the viewer say "aww" at first glance.

## Files

- `main.py` — the entrypoint; draws the puppy and writes `/output/entry.png`
- `STRATEGY.md` — why this picture should win the pairwise judging
- `LICENSE` — MIT
