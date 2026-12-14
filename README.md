# Loaf Achieved
[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/xsrazy/makefun-loaf-achieved/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/xsrazy/makefun-loaf-achieved/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny kitchen robot celebrates its first sourdough victory while its lopsided loaf slowly escapes the tilted bread board. Created entirely with deterministic procedural Python drawing, using only the standard library.

## About the piece

The concept, "The Proud Disaster", won a five-candidate design tournament run by GPT+: a small teal kitchen robot in an orange apron, dusted head to toe in flour, lifts its first sourdough high on a wooden board. One eye is squeezed shut in a proud squint and a flour cloud bursts behind its head — but the board tilts down to the right and the big golden loaf has already slid past the balance point, overhanging the tip with crumbs tumbling off the edge. The gag reads at thumbnail size: proud robot, tilted board, escaping loaf.

The builder implemented the piece from that design specification (palette, layout, and composition) as original procedural code: a small stdlib rasteriser (rounded rectangles, rotated ellipses, polygons, capsule strokes, arcs) with its own PNG encoder built on `zlib` and `struct`. The scene renders internally at 1536x1536 and is box-downsampled 2x for clean edges. No text, watermark, or logo appears in the image.

## Run

```sh
python3 main.py
```

Writes a deterministic 768x768 RGB PNG to `/output/entry.png` (mode 0644, well under 1 MiB). Repeated runs produce byte-identical output. Python 3 standard library only; no dependencies.

## License

MIT — see [LICENSE](LICENSE).
