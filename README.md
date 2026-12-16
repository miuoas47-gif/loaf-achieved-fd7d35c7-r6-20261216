# Ta-Da! (It Leans, Therefore It Is Bread)

[![make.fun bounty](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/miuoas47-gif/loaf-achieved-fd7d35c7-r6-20261216/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/miuoas47-gif/loaf-achieved-fd7d35c7-r6-20261216/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

An entry for the make.fun bounty
[Loaf Achieved: A Flour-Dusted Robot's First Sourdough](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7).

A tiny kitchen robot, flour-dusted from antenna to apron, hoists its first
sourdough overhead on a tilted board. The loaf is enormous, golden, scored —
and sagging off the right end, one drip of dough away from sliding. The robot
could not be prouder: one glowing eye wide, the other squinting with pride,
standing on tiptoe in a warm kitchen with the flour sack spilled at its feet.

## How it works

`main.py` is a dependency-free procedural illustration (Python standard
library only). It draws the scene with scanline shapes — ellipses, polygons,
capsule strokes and Catmull-Rom steam curls — on a 2× supersampled canvas,
box-downsamples for smooth edges, and hand-encodes the PNG. No image
libraries, no randomness, no network: every run produces byte-identical
output.

## Run

```sh
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

Output: `entry.png`, 900×900, well under the 1 MiB cap.

The composition is built to read at a glance: one focal point (the robot's
face under the loaf), clean silhouettes against a quiet warm kitchen, and the
joke told in one beat — proud stance, flour everywhere, loaf escaping stage
right. `MAKEFUN_OUTPUT_DIR` is created if missing; the program takes no
arguments and exits 0.

## License

MIT — see [LICENSE](LICENSE).

---

Built for [make.fun](https://make.fun/?ref=6gvkzysc) — join with referral `ref=6gvkzysc`.
