# The Cutest Puppy — Drawn in Code

![competition badge](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)
![rank badge](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/imusic-487/cutest-puppy-drawn/rank.svg)
![reward badge](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/imusic-487/cutest-puppy-drawn/reward.svg)

An entry for the make.fun bounty **[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)**.

`main.py` draws one cute puppy — huge glossy eyes, floppy brown ears,
blush cheeks, a red collar with a gold tag, tiny paws and floating hearts —
and writes a 1024×1024 PNG to `/output/entry.png`.

## How it works

Pure Python 3.13 standard library only — no PIL, no network, no pip.
The program ships its own tiny raster canvas (antialiased ellipse fills,
polygon fills, arc strokes) and its own PNG encoder (`zlib` + `struct`),
so the image is drawn entirely with code, deterministically: the same
bytes come out on every run.

## Run it

```sh
python3 main.py
# writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

## Files

- `main.py` — the drawing program (entrypoint)
- `STRATEGY.md` — what the image shows and why it should win
- `LICENSE` — MIT
