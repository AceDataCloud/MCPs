"""Check whether an image is usable as a transparent, padded UI icon."""

import argparse
import json
from pathlib import Path

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("icon", type=Path)
    parser.add_argument(
        "--min-padding", type=int, default=1, help="Minimum transparent pixels on every edge"
    )
    args = parser.parse_args()
    if args.min_padding < 0:
        parser.error("padding must be nonnegative")
    try:
        with Image.open(args.icon) as image:
            if getattr(image, "n_frames", 1) != 1:
                parser.exit(1, "expected a single-frame icon\n")
            alpha = image.convert("RGBA").getchannel("A")
    except (OSError, ValueError) as error:
        parser.exit(1, f"cannot read icon: {error}\n")
    bounds = alpha.getbbox()
    if not bounds:
        parser.exit(1, "icon is fully transparent\n")
    if alpha.getextrema()[0] != 0:
        parser.exit(1, "icon has no fully transparent pixels\n")
    left, top, right, bottom = bounds
    padding = [left, top, alpha.width - right, alpha.height - bottom]
    print(json.dumps({"visible_bounds": bounds, "padding_left_top_right_bottom": padding}))
    if min(padding) < args.min_padding:
        parser.exit(1, f"visible content violates the {args.min_padding}px padding requirement\n")


if __name__ == "__main__":
    main()
