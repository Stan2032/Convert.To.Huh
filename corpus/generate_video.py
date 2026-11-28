#!/usr/bin/env python3
"""Generate video specimens with ffmpeg's built-in test sources.

    python3 corpus/generate_video.py      # needs ffmpeg

Four 2 s clips, 320x240 at 25 fps, each encoded LOSSLESSLY as FFV1 in
Matroska (see SPECIMENS below). Every lossy edge is measured against them, so
they must carry no loss of their own. `-bitexact` and stripped metadata make
the bytes reproducible on the same ffmpeg version.

One clip was not enough: the same edge scores SSIM 0.99 on `reference` and
0.67 to 0.82 on `grain` (docs/RESEARCH.md §20.4).

Synthetic, as all video here is: the Govdocs1 tier contains no video files
(docs/RESEARCH.md §20).
"""
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "video"


# name -> (lavfi source, what it stresses). Only reference.mkv is committed;
# the others are 1.7 to 4 MB each and regenerate byte-identically on the same
# ffmpeg build (checked on 6.1.1), so they are built, not stored.
SPECIMENS = {
    "reference": ("testsrc2=size=320x240:rate=25:duration=2",
                  "moving gradients, text, a sweeping clock"),
    "grain":     ("testsrc2=size=320x240:rate=25:duration=2,noise=alls=24:allf=t+u",
                  "the same picture under temporal film-grain-like noise"),
    "screen":    ("life=size=320x240:rate=25:mold=10:ratio=0.2:death_color=#1e3c78:"
                  "life_color=#f0d264:seed=7,trim=duration=2",
                  "flat two-colour cells with hard edges, as in screen content"),
    "gradient":  ("mandelbrot=size=320x240:rate=25,trim=duration=2",
                  "smooth colour gradients under a continuous zoom"),
}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (src, what) in SPECIMENS.items():
        dest = OUT / f"{name}.mkv"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src,
             "-c:v", "ffv1", "-level", "3", "-pix_fmt", "yuv420p",
             "-map_metadata", "-1", "-fflags", "+bitexact", "-flags", "+bitexact",
             str(dest)],
            check=True,
        )
        print(f"  {dest.name:<16} {dest.stat().st_size:>8} bytes  320x240 25fps 2s FFV1  {what}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
