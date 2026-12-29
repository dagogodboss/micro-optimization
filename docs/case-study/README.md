# Case study: a PyTorch model and its desktop app

The skill was used on a private machine-learning project on 28 and 29 December 2026. The project's code is not public, so the names are removed and the key numbers are in [`results.json`](results.json).

![Time left after each change](time-saved.svg)

| What | Before | After | Faster | Fix |
|---|---|---|---|---|
| Wait before training starts | 69 min | 85 s | 48x | Save the prepared data once and reuse it |
| Scoring 1,250 items | 1,034 s | 79 s and 81 s (two models) | 13x | Half precision, on both GPUs |
| One job in the desktop app | 155 s | 90 s | 1.7x | Run two model passes as one batch |

The first two save about 1 h 20 min of GPU time on every training run. **Training itself, 82% of a run, is not faster.** The skill found no safe way to speed it up, so a whole run is not 10x faster.

## The fake speedup

`torch.compile` cut a training step from 0.80 s to 0.54 s. It looked like a 1.5x win.

A check on the output showed that it was computing wrong values. On the same batch and weights, the loss was 3.07 instead of 1.72. With two GPUs it became `NaN` on the second step. The change was rejected.

This was half precision on a Tesla T4 with torch 2.11. In full precision the compiled loss was correct.

**A benchmark that never checks the output can reward broken code.**

## Is the output still right?

| Check | Before | After |
|---|---|---|
| Bits per byte, model A | 2.4845 | 2.4845 |
| Bits per byte, model B | 2.4123 | 2.4122 |
| Match rate, model A | 0.704 | 0.7016 |
| Match rate, model B | 0.7552 | 0.7544 |

The match rate has a standard error of 0.013, so those differences are noise. In the app, 500 of 500 choices matched the old code when both got the same inputs and seeds.

## Other ideas rejected

- **Sliding-window attention** was slower: 0.91 s against 0.71 s.
- **One model copy per GPU** was slower: 0.81 s against 0.77 s.
- **Fused AdamW** was within the noise: 0.77 s against 0.80 s.

## Limits

- The GPU numbers come from two Tesla T4s, and most were measured once.
- The 85 s needs data that was prepared earlier, which is a one-time job. Unpacking takes another 59 s, and the old 69 min leaves out that step too.
- The app times are the median of three before and after pairs on a busy M1 Mac. One pair went the other way.
- The skill was upgraded for this work, with a step that turns a profile into a ranked todo list. That upgrade is not in this repository yet.
