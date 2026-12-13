# Loaf Achieved

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![Rank](https://make.fun/badge/rank/heruruben-hub/loaf-achieved-20261214.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![Reward](https://make.fun/badge/reward/heruruben-hub/loaf-achieved-20261214.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny earnest kitchen robot that lost a fight with a bag of flour — apron and
face dusted white, one glowing eye wide with pride and the other squinting
happily — hoisting its first sourdough overhead on a tilted board. The loaf is
hilariously lopsided: a tall proud dome on one side, the other side sagging
and drooping over the board's edge like it might slide off at any second.

The picture is drawn procedurally with the Python standard library only: a
small rasterizer (gradients, rounded rectangles, ellipses, polygons, arcs,
alpha blending, soft glows) over an RGB pixel buffer, encoded to PNG by hand
with `zlib` + `struct`. No third-party dependencies.

Warm kitchen included: sunlit window, hanging pans, a shelf of jars, a mixing
bowl, a rolling pin, a tipped-over flour sack, and flour dust everywhere.

## Run

```bash
python3 main.py
```

Writes a 1024×1024 PNG to `/output/entry.png` (falls back to `./entry.png`
if `/output` is not writable).

Entered via make.fun — join with my referral: https://make.fun/r/kh6903y0
