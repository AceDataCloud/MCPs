"""Compare the first and last decoded frames of a local clip intended to loop."""

import argparse
import json
import math
import subprocess
from pathlib import Path

# Keep memory bounded and use a fixed sample grid across source resolutions.
WIDTH, HEIGHT = 64, 64


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", type=Path)
    parser.add_argument(
        "--max-mean-delta",
        type=float,
        default=8.0,
        help="Maximum mean absolute RGB difference on the 0–255 scale",
    )
    args = parser.parse_args()
    if (
        not args.clip.is_file()
        or not math.isfinite(args.max_mean_delta)
        or not 0 <= args.max_mean_delta <= 255
    ):
        parser.error("supply a local clip and a threshold between 0 and 255")
    path = str(args.clip.resolve())
    base = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-xerror",
        "-protocol_whitelist",
        "file",
        "-i",
        path,
        "-map",
        "0:V:0",
        "-an",
        "-sn",
        "-dn",
    ]
    try:
        # Count actual frames; a duration-based seek can miss the last frame.
        count = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-protocol_whitelist",
                "file",
                "-select_streams",
                "V:0",
                "-count_frames",
                "-show_entries",
                "stream=nb_read_frames",
                "-of",
                "csv=p=0",
                path,
            ],
            capture_output=True,
            check=True,
            text=True,
            timeout=30,
        )
        last = int(count.stdout.strip()) - 1
        if last < 1:
            raise ValueError("a loop fixture must contain at least two frames")
        filters = f"select='eq(n,0)+eq(n,{last})',scale={WIDTH}:{HEIGHT}:flags=area"
        result = subprocess.run(
            [
                *base,
                "-vf",
                filters,
                "-fps_mode",
                "passthrough",
                "-frames:v",
                "2",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "pipe:1",
            ],
            capture_output=True,
            timeout=30,
            check=True,
        )
        stride = WIDTH * HEIGHT * 3
        if len(result.stdout) != 2 * stride:
            raise ValueError("could not read both endpoint frames")
        frames = result.stdout[:stride], result.stdout[stride:]
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"cannot decode first/last frame: {error}\n")
    delta = sum(abs(a - b) for a, b in zip(*frames, strict=True)) / len(frames[0])
    print(json.dumps({"sample_width": WIDTH, "sample_height": HEIGHT, "mean_rgb_delta": delta}))
    if delta > args.max_mean_delta:
        parser.exit(
            1, f"loop seam exceeds the mean RGB difference threshold {args.max_mean_delta}\n"
        )


if __name__ == "__main__":
    main()
