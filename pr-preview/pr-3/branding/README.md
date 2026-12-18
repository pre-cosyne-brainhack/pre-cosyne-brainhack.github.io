# Branding

The Pre-COSYNE Brainhack organization logo, and the script that draws it.
Each edition's site dresses it for its year (the 2027 edition lives in [`hackathon2027`](https://github.com/pre-cosyne-brainhack/hackathon2027/tree/main/docs/branding)).

| File              | What it is                                                                   |
| ----------------- | ---------------------------------------------------------------------------- |
| `logo.svg`        | The logo, for light backgrounds.                                             |
| `logo-dark.svg`   | The logo, for dark backgrounds.                                              |
| `logo-mono.svg`   | The logo in navy alone, for print and stickers.                              |
| `logo-small.svg`  | Heavier lines and larger tiles, for avatars and favicons at 40 px and under. |
| `logo-avatar.png` | `logo.svg` on a cream square, 1024 px, for the GitHub organization.          |

## Artistic statement

COSYNE alternates between Lisbon and Montreal.
So our logo reflects the spirit of both cities:

- Lisbon's, covered it in blue tile - a nod to the azulejo, the painted, glazed tile that has dressed Lisbon's churches, palaces and house fronts for five centuries, most famously in cobalt blue on white.
- Montréal's, the brain in binary, inspired by Mila, the institute Yoshua Bengio founded and one of the largest academic deep-learning labs in the world - the original design of the 2025 hackathon logo.

## What the logo says

The right hemisphere is the 2025 (Montréal) logo's: its folds, its 0s and 1s, and its red squares.
The left hemisphere mirrors those folds and swaps the digits for blue tilework, after the 2026 (Lisbon) logo.
Its tiles answer the right side's content: a diamond for 1, a ring for 0, and a gold hollow diamond opposite each red square.

## Redrawing it

```bash
pip install shapely pyyaml
python branding/make_logo.py
```

`geometry.yaml` holds the numbers the script draws from: the fold centerlines and the digits' positions.
The colors, and how far a motif may shrink to fit a cut tile, are constants at the top of `make_logo.py`; the line weights and tile size are the arguments of its `brain()`.
`logo-avatar.png` is rendered from `logo.svg` by hand (832 px, centered on a 1024 px square of `#F4F0E6`); redo it after changing the logo.
