[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/zalana28/robot-bake-1648-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/zalana28/robot-bake-1648-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)

# One Image: A Friendly Robot Trying to Bake Bread

A tiny, earnest kitchen robot — chef hat tilted, cherry antenna bobbing, dusted head-to-toe in flour — proudly holds out its sourdough loaf on a wooden board. The loaf is hilariously lopsided: one side puffed up like a proud hill with three scoring slashes, the other slumped and folded over the edge of the board, blister and all. A brave cut slice leans against it. Around them: a sunny window with wheat on the sill, heart-labelled jars, hanging utensils, a spilled flour sack with its rolling pin, a bowl of dough, eggs, and string lights. No lettering anywhere.

![entry](entry.png)

## Run

Python 3 with Pillow.

```sh
python3 main.py
```

Writes a deterministic 1024×1024 `entry.png`. Output path resolution:
`$OUTPUT_PATH` if set, else `$OUTPUT_DIR/entry.png`, else
`/output/entry.png` when that directory exists, else `entry.png` next to
`main.py`. The scene is painted fresh with Pillow at 2× supersampling
and downsampled; the only randomness is a fixed-seed flour-dust scatter,
so reruns are byte-identical.
