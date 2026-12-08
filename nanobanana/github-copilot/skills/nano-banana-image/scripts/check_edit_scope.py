"""Verify that a local raster edit changes only a developer-approved region."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument(
        "allowed", type=Path, help="Black/white mask: white permits changes, black protects pixels"
    )
    parser.add_argument(
        "--tolerance", type=int, default=0, help="Ignore per-channel differences at or below 0–255"
    )
    args = parser.parse_args()
    if not 0 <= args.tolerance <= 255:
        parser.error("tolerance must be in the range 0–255")
    try:
        with (
            Image.open(args.before) as a,
            Image.open(args.after) as b,
            Image.open(args.allowed) as m,
        ):
            if len({a.size, b.size, m.size}) != 1:
                parser.exit(1, "before, after and permission mask must have the same dimensions\n")
            if any(getattr(im, "n_frames", 1) != 1 for im in (a, b, m)):
                parser.exit(1, "only single-frame inputs are supported\n")
            if m.mode not in ("1", "L"):
                parser.exit(1, "supply a single-channel black/white mask\n")
            mask = m.convert("L")
            if sum(mask.histogram()[1:255]):
                parser.exit(1, "mask pixels must be black or white\n")
            diff = ImageChops.difference(a.convert("RGBA"), b.convert("RGBA"))
    except (OSError, ValueError) as error:
        parser.exit(1, f"cannot read edit inputs: {error}\n")
    red, green, blue, alpha = diff.split()
    largest = ImageChops.lighter(ImageChops.lighter(red, green), ImageChops.lighter(blue, alpha))
    changed = largest.point(lambda n: 255 if n > args.tolerance else 0)
    allowed = ImageChops.multiply(changed, mask).histogram()[255]
    protected = ImageChops.multiply(changed, ImageChops.invert(mask))
    outside = protected.histogram()[255]
    print(
        json.dumps(
            {
                "changed_inside": allowed,
                "changed_outside": outside,
                "outside_bounds": protected.getbbox(),
            }
        )
    )
    if outside:
        parser.exit(1, "edit changed protected pixels\n")
    if not allowed:
        parser.exit(1, "no edit detected inside the permitted region\n")


if __name__ == "__main__":
    main()
