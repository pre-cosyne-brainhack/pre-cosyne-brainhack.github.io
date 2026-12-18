"""Draws the Pre-COSYNE Brainhack organization logo as SVG files next to this script.

The right hemisphere is the 2025 (Montreal) logo's: its folds, digits and red squares.
The left hemisphere mirrors those folds and swaps the digits for tilework, after the 2026 (Lisbon) logo.

Usage: python make_logo.py    (needs shapely and pyyaml)
"""

import math
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polylabel, unary_union

import yaml

HERE = Path(__file__).parent
GEOMETRY = yaml.safe_load((HERE / "geometry.yaml").read_text())
FOLDS = GEOMETRY["folds"]
GLYPHS = GEOMETRY["glyphs"]

LIGHT = {"ink": "#14263F", "blue": "#2A5CA8", "pale": "#DCE7F5", "red": "#E5383B", "gold": "#F0BD52", "paper": "#FFFFFF"}
DARK = {"ink": "#EAF0F8", "blue": "#5B8FE0", "pale": "#22395C", "red": "#FF5A5F", "gold": "#FFE2A0", "paper": "#0E1A2B"}
MONO = {key: "#14263F" for key in LIGHT} | {"paper": "none", "blue": "none"}

CORNER_RADIUS = 2.4
# The smallest a motif may shrink to, as a share of its full size, to fit a tile a fold or the outline cuts.
MOTIF_MIN = 0.6


def n(value):
    """A coordinate, trimmed to two decimals."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


def mirror(points):
    return [(100 - x, y) for x, y in points]


def rounded(points, radius=CORNER_RADIUS):
    """A polyline with its corners rounded: the SVG path data, and the same curve as dense points."""
    points = [tuple(p) for p in points]
    data = f"M{n(points[0][0])} {n(points[0][1])}"
    dense = [points[0]]
    for before, corner, after in zip(points, points[1:], points[2:]):
        to_before = math.dist(corner, before)
        to_after = math.dist(corner, after)
        r = min(radius, to_before / 2, to_after / 2)
        start = tuple(c + (b - c) * r / to_before for b, c in zip(before, corner))
        end = tuple(c + (a - c) * r / to_after for a, c in zip(after, corner))
        data += f"L{n(start[0])} {n(start[1])}Q{n(corner[0])} {n(corner[1])} {n(end[0])} {n(end[1])}"
        for step in range(9):
            t = step / 8
            dense.append(
                tuple(
                    (1 - t) ** 2 * s + 2 * t * (1 - t) * c + t**2 * e
                    for s, c, e in zip(start, corner, end)
                )
            )
    data += f"L{n(points[-1][0])} {n(points[-1][1])}"
    dense.append(points[-1])
    return data, dense


def polygon_path(polygon):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in polygon.exterior.coords[:-1]) + "Z"


def glyph(kind, x, y, length, theme, weight):
    """One piece of the right hemisphere's binary content."""
    ink, red = theme["ink"], theme["red"]
    if kind == "0":
        return f'<rect x="{n(x - 1.45)}" y="{n(y - 1.95)}" width="2.9" height="3.9" rx="1.2" fill="none" stroke="{ink}" stroke-width="{n(weight)}"/>'
    if kind == "1":
        return f'<path d="M{n(x - 0.9)} {n(y - 1.25)}L{n(x + 0.3)} {n(y - 2.1)}V{n(y + 2.1)}" fill="none" stroke="{ink}" stroke-width="{n(weight)}" stroke-linecap="round" stroke-linejoin="round"/>'
    if kind == "dot":
        return f'<rect x="{n(x - 0.75)}" y="{n(y - 0.75)}" width="1.5" height="1.5" rx="0.35" fill="{ink}"/>'
    if kind == "dash":
        return f'<path d="M{n(x - length / 2)} {n(y)}H{n(x + length / 2)}" stroke="{ink}" stroke-width="{n(weight + 0.2)}" stroke-linecap="round"/>'
    return f'<rect x="{n(x - 1.6)}" y="{n(y - 1.6)}" width="3.2" height="3.2" rx="0.7" fill="none" stroke="{red}" stroke-width="{n(weight)}"/>'


def tiles(free, pitch, theme):
    """The tilework of the left hemisphere, built on the right and mirrored: joints, then one motif per tile.

    The motifs answer the right side's content: a diamond for 1, a ring for 0, and a hollow accent diamond
    on the tiles opposite the red squares.
    A tile cut by a fold or the outline keeps its motif, moved into the part left showing and shrunk if it must be:
    only slivers too thin for one stay bare.
    """
    reach = math.ceil(50 / pitch)
    joints = []
    for k in range(-reach, reach + 1):
        joints.append(LineString([(50 + pitch * k, 0), (50 + pitch * k, 100)]))
        joints.append(LineString([(50, 50 + pitch * k), (100, 50 + pitch * k)]))
    data = ""
    for joint in joints:
        clipped = joint.intersection(free)
        for piece in getattr(clipped, "geoms", [clipped]):
            if piece.geom_type == "LineString" and piece.length > 0.8:
                (x1, y1), (x2, y2) = mirror(piece.coords)[0], mirror(piece.coords)[-1]
                data += f"M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}"
    out = f'<path d="{data}" stroke="{theme["pale"]}" stroke-width="{n(pitch * 0.07)}"/>'

    full = pitch * 0.3
    smallest = full * MOTIF_MIN
    inset = pitch * 0.1
    motifs = []
    for a in range(reach):
        for b in range(-reach, reach):
            x, y = 50 + pitch * (a + 0.5), 50 + pitch * (b + 0.5)
            cell = box(x - pitch / 2 + inset, y - pitch / 2 + inset, x + pitch / 2 - inset, y + pitch / 2 - inset)
            shown = cell.intersection(free)
            for piece in getattr(shown, "geoms", [shown]):
                if piece.geom_type != "Polygon" or piece.is_empty:
                    continue
                spot = Point(x, y) if Point(x, y).buffer(full).within(piece) else polylabel(piece, 0.02)
                half = min(full, piece.boundary.distance(spot))
                if half >= smallest:
                    motifs.append((spot.x, spot.y, half, a + b))
    accents = set()
    for g in GLYPHS:
        if g["kind"] == "red":
            accents.add(min(motifs, key=lambda m: math.dist(m[:2], (g["x"], g["y"])))[:2])
    for x, y, half, parity in motifs:
        mx = 100 - x
        diamond = f"M{n(mx)} {n(y - half)}L{n(mx + half)} {n(y)}L{n(mx)} {n(y + half)}L{n(mx - half)} {n(y)}Z"
        if (x, y) in accents:
            out += f'<path d="{diamond}" fill="none" stroke="{theme["gold"]}" stroke-width="{n(pitch * 0.13)}" stroke-linejoin="round"/>'
        elif parity % 2 == 0:
            out += f'<path d="{diamond}" fill="{theme["pale"]}"/>'
        else:
            out += f'<circle cx="{n(mx)}" cy="{n(y)}" r="{n(half * 2 / 3)}" fill="none" stroke="{theme["pale"]}" stroke-width="{n(pitch * 0.13)}"/>'
    return out


def brain(theme, fold_width=2.0, glyph_weight=1.1, pitch=7.0):
    """The logo's drawing, as SVG elements on a 100 x 100 canvas.

    The tile pitch is picked to leave the fewest slivers between the tiles' joints and the folds.
    """
    paths = [rounded(fold) for fold in FOLDS]
    lines = [LineString(dense) for _, dense in paths]
    # The outline is drawn as separate strokes that meet at the junctions: a small buffer joins them into one ring.
    outline = unary_union([line.buffer(0.6) for line in lines])
    outline = max(getattr(outline, "geoms", [outline]), key=lambda part: part.area)
    silhouette = Polygon(outline.exterior)
    free = silhouette.difference(unary_union([line.buffer(fold_width / 2 + 0.35) for line in lines]))

    right_folds = "".join(data for data, _ in paths)
    left_folds = "".join(rounded(mirror(fold))[0] for fold in FOLDS)
    stroke = f'fill="none" stroke="{theme["ink"]}" stroke-width="{n(fold_width)}" stroke-linecap="round" stroke-linejoin="round"'
    right_fill = polygon_path(silhouette)
    left_fill = polygon_path(Polygon(mirror(silhouette.exterior.coords)))

    out = f'<path d="{left_fill}" fill="{theme["blue"]}"/>'
    out += tiles(free, pitch, theme)
    out += f'<path d="{left_folds}" {stroke}/>'
    out += f'<path d="{right_fill}" fill="{theme["paper"]}"/>'
    out += f'<path d="{right_folds}" {stroke}/>'
    for g in GLYPHS:
        out += glyph(g["kind"], g["x"], g["y"], g.get("length", 0), theme, glyph_weight)
    return out


def svg(inner, title):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 104 104" role="img">'
        f"<title>{title}</title>{inner}</svg>\n"
    )


def main():
    title = "Pre-COSYNE Brainhack"
    (HERE / "logo.svg").write_text(svg(brain(LIGHT), title))
    (HERE / "logo-dark.svg").write_text(svg(brain(DARK), title))
    (HERE / "logo-mono.svg").write_text(svg(brain(MONO), title))
    # Heavier lines and larger tiles, for avatars and favicons at 40 px and under.
    (HERE / "logo-small.svg").write_text(svg(brain(LIGHT, fold_width=2.8, glyph_weight=1.4, pitch=8.75), title))


if __name__ == "__main__":
    main()
