Sourav Dhar · GitHub @sourav-dhar · Team 12 rotation, for Team 5

# Looped transformers: a personal research note, not a proposal for the trainer

**Proxy results, not a production claim. Not a recommendation for our model's design.**

Personal research on looped transformers, kept as a note. I am a Team 12 rotation member; this is not Team 5's work, and I may have got things wrong, so please correct me.

## Terms (Team 5 lead, CAP 30 Nov 16:28 IST)

> A looped middle block is a separate question from design task 6, so it stays outside those four comparisons and outside #946. The block on main stays one stream. Your early screen can stay your note: off by default, labeled below the 49M to 100M protocol, and out of config v1. I am not taking it into the trainer.

- **Off by default:** with both new keys absent the patched harness equals the base commit bit for bit (live check, `tests/looped_switches_off_check.py`).
- **Below the protocol:** everything is a proxy or an early screen (the Mac screen: about 1.6M real tokens, one seed, 176M parameters, 300 of 1,221 steps).
- **Out of config v1 and not in the trainer:** nothing under `harness/`, `configs/` or `tests/` changes; the harness change is a text patch applied to a scratch copy; the arm files live here.

## In one minute

- The released Inkling 2 Mini declares 3 passes, so every other count is out of distribution (OOD); its loss is lowest at 3, and 1 pass costs +51.6% [49.3, 53.9].
- The variable-loop research model, trained for 1 to 5 passes, loses 3.5% [3.3, 3.8] at 1 pass, so most of the released model's 1-pass penalty comes from running it off its trained count; a gap of about 2 points over English remains for Indic and code.
- NVFP4 and IQ4_NL differ by at most 0.0006 bpb pooled. Generation is close to linear in layer visits (41.9, 21.9 and 12.7 tok/s at 1, 3 and 6 passes).
- Part B: a patch adds four arms (AR, IM, IL, SM); 30 checks pass, 29 of 29 planted bugs are caught, and the Team 5 suite is unchanged (511 passed, 13 skipped, 524 collected, the same as the branch's parent commit).
- Mac early screen (176M parameters, one seed, 300 steps): no ranking; IM's step costs 1.75 times R's.

## What is in this pull request: the result and the log

Setup: everything is under `teams/05-architecture/lab5/looped/`. The result is what the README quotes; the log is what it was computed from.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="figures/map-dark.svg"><img src="figures/map-light.svg" alt="Result in the repository, 35 log files in a release asset, five scripts between them" width="880"></picture></p>

The per-document losses and the per-run and per-step records (about 8,100 lines) are in a release asset, `looped-note-logs-v1.tar.gz`; `LOGS.md` has its sha256 and the rebuild commands. The tests, `run_checks.sh` and the planted bugs do not need it. I am happy to drop any part of it or put it back in the repository, as TSAI prefers.

## Part A: Inkling 2 Mini on a Mac

Setup: the released `Inkling-2-Mini-IQ4_NL.gguf` declares 24 layers, a loop over layers 6 to 17 and `loop.count = 3` (`inkling2_mini/results/meta_loop_released_iq4nl.json`); the variable-loop file is the same graph with `loop.varying = true`.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="figures/loop-dark.svg"><img src="figures/loop-light.svg" alt="The Inkling loop: prelude, a core that runs 3 passes with a gated message, coda" width="880"></picture></p>

Setup: Apple M6 Mac, 32 GB, llama.cpp aa631e0 (Metal), ctx 2048, 180 held-out documents (15 slices, 532,013 scored bytes), one run per cell; bpb = total NLL in nats / (scored UTF-8 bytes x ln 2); point estimate [95% interval of a slice-stratified document bootstrap, 2,000 resamples, seed 0]. Not comparable with llama-perplexity or the Team 5 harness. Every count other than 3 is OOD for the released model; 6 is outside the variable-loop model's training range.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="figures/bpb-dark.svg"><img src="figures/bpb-light.svg" alt="Held-out bpb against passes: released model lowest at 3, variable-loop model flat" width="880"></picture></p>

<details><summary>The numbers behind the figure</summary>

Setup: as the figure above; point estimate [95% interval].

| passes | released IQ4_NL, bpb | variable-loop model, bpb |
|---|---|---|
| 1 | 0.7486 [0.7247, 0.7708] (OOD) | 0.5080 [0.4886, 0.5275] |
| 2 | 0.7040 [0.6794, 0.7258] (OOD) | 0.4983 [0.4793, 0.5177] |
| 3 | 0.4937 [0.4744, 0.5125] | 0.4908 [0.4719, 0.5100] |
| 4 | 0.5918 [0.5706, 0.6122] (OOD) | 0.4901 [0.4714, 0.5091] |
| 5 | 0.5652 [0.5436, 0.5856] (OOD) | 0.4901 [0.4713, 0.5090] |
| 6 | 0.5085 [0.4890, 0.5277] (OOD) | 0.4906 [0.4719, 0.5095] (outside its training range) |

</details>

The released model is best at its declared 3 passes. On it, 1 pass costs 26% more on English, 48 to 68% on each Indic slice and 65% on code; on the variable-loop model, 1.8% on English and about 3 to 5% on Indic and code. A small excess over English remains (Indic +2.1 points [+1.6, +2.8], code +2.2 [+1.4, +3.0], relative; not resolved per byte). Two checkpoints do not measure what the loop is worth against a model trained without it. Per-slice tables, NVFP4, speed and memory: `inkling2_mini/README.md`.

Setup: Apple M6 Mac, llama.cpp aa631e0 (Metal, f16 KV), 128 greedy tokens at batch 1, mean of 3 repetitions after a warm-up, released IQ4_NL file; layer visits = 6 + 12 x passes + 6.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="figures/speed-dark.svg"><img src="figures/speed-light.svg" alt="Decode speed against passes, 41.9 to 12.7 tokens per second" width="880"></picture></p>

## Part B: the loop in Team 5's harness (a patch)

Setup: dry run 2 shape (512 wide, 8 layers, 16 routed experts top-2 plus 1 shared, KAS head); parameters from `arithmetic/arm_arith.py`; the lab runs experts densely. All arms are off by default.

| arm | what it is | new keys (`model.`) | stored parameters | layer applications |
|---|---|---|---|---|
| R | dry run 2's model | none | 176,398,881 | 8 |
| AR | attention residuals, blocks of 2, no loop | `attn_res_block: 2` | 176,407,073 | 8 |
| IM | AR plus Inkling's loop over the middle half (core 2-5, 3 passes) | `attn_res_block: 2`, `layer_loop: {kind: inkling, start: 2, end: 6, passes: 3, gate_rank: 16}` | 176,939,553 | 16 |
| IL | the loop over the last half (core 4-7) | as IM with `start: 4, end: 8` | 176,939,553 | 16 |
| SM | SMELT: middle half repeated twice on R | `layer_loop: {kind: repeat, start: 2, end: 6, passes: 2}` | 176,398,881 | 12 |

- **Patch:** `harness_loop.patch` (4 files, +312/-10, base `1712677c`) applies to a scratch copy only; see `PATCH.md`.
- **Checks:** `run_checks.sh` gives 30 passed, 50 subtests (CPU, torch 2.14.1 or newer); the switches-off check is live (base and patched harness, fresh interpreters, bit for bit). Below torch 2.14.1 the 3 resume checks skip with a message, because Team 7's checkpoint loader needs the pin (torch 2.9.1: 27 passed, 3 skipped). `run_checks.sh --planted`: 29 of 29 planted bugs caught.
- **Suite:** `pytest teams/05-architecture` on this branch collects the same 524 tests as its parent commit `0f4cf34f` and gives the same result, 511 passed, 13 skipped (88 subtests); at the patch's base `1712677c` it is 485 collected, 473 passed, 12 skipped. Nothing of this folder is collected.
- **Limits:** the reference forward is a transcription of llama.cpp checked on a small model; Inkling's own layer internals are not ported; I do not know how Thinking Machines trained the gate.

## Mac early screen (R, AR, IM)

Setup: early screen on a Mac GPU, below the 49M to 100M protocol: dry run 2's 176M-parameter shape, about 1.6M real tokens (5,285 per step x 300), one seed (1234), 300 of 1,221 steps, rows of 1024, fp32, trainer in smoke mode, not bit-reproducible on MPS; proposed, to be tested to TSAI's protocol. Held-out bpb on the full held-out set (1,059 documents).

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="figures/screen-dark.svg"><img src="figures/screen-light.svg" alt="Mac early screen: bpb and seconds per step for R, AR and IM; no ranking is claimed" width="880"></picture></p>

**No ranking is claimed.** One seed, clipping on all 300 steps and an early router collapse in every arm. Pooled bpb at step 300 is above step 0 because the training text is English only (R: Indic mean 1.62 to 2.28, English 3.19 to 2.07). Dry run 2's pooled bpb moved by up to 0.29 between consecutive evals (`lab5/router_balance/dryrun2_report.md`), more than any gap here (AR -0.139, IM -0.113 against R). Measured on this Mac, IM's step is 1.75 times R's. Telemetry and reproduce steps: `screen/README.md`.

Per-arm numbers (step-0 and step-300 bpb, English and Indic mean, s/step, tok/s, memory): `screen/results/summary.md`.

Cost arithmetic for a protocol-size test is in `arithmetic/README.md`. It is arithmetic only: no values are proposed, no job is requested, and whether anything runs is TSAI's decision.

## What this does not show

- Anything about our model: Part A is a public model, the screen is 176M parameters for 300 steps, and nothing here is a recommendation for our design.
- That looping helps at the protocol's size, depth, width, expert count or data mix (8 layers against Inkling's 24, 16 experts against 128, one English shard).
- A ranking of R, AR and IM.
- What the loop is worth: two checkpoints, no model trained without the loop, 180 short documents, one quantisation, no downstream tasks.
- That DSpark or any other draft helps (that is the G12 pull request).

## Data and licences

- **Licences.** `thinkingmachines/Inkling-2-Mini` and `thinkingmachines/TML-d24-varloop-research` are Apache-2.0 (the ggml-org GGUF pages declare none of their own). Held-out text: ODC-By 1.0 (C4, FineWeb-2, OpenWebMath, peS2o) and MIT (The Vault), per `heldout_manifest.json` of `teams/05-architecture/heldout_v1`.
- **Contamination.** `heldout_v1` is held out from our course model, not from Inkling: its sources are public and may be in Inkling's training data. The numbers are about how loss moves with the pass count, not absolute quality.
- **Held-out text is not in this folder;** only document ids and losses are.

## Sources

- Thinking Machines, release post: https://thinkingmachines.ai/news/inkling-2-mini/.
- Variable-loop model card: https://huggingface.co/thinkingmachines/TML-d24-varloop-research at revision `91a57fe2`.
- ggml-org GGUF pages (revisions in `inkling2_mini/results/files.json`): https://huggingface.co/ggml-org/Inkling-2-Mini-GGUF at `0bdc5806` (the KL numbers I did not measure) and https://huggingface.co/ggml-org/TML-d24-varloop-research-GGUF at `7af7f5e1`.
- transformers 5.24.1 (PyPI), `models/inkling2_loop`, for the `_init_weights` reading in `PATCH.md`.
- SMELT: arXiv 2609.01343 (equations 8 and 9, used for arm SM).
- Attention Residuals, Kimi Team, arXiv 2603.15031, as cited by the Inkling post.

## Files

| folder or file | what it is |
|---|---|
| `PATCH.md`, `harness_loop.patch` | the harness change (base `1712677c`), how to apply it, checks |
| `arms/` | the four arm files (AR, IM, IL, SM); R is `dryrun2.yaml` |
| `tests/`, `run_checks.sh` | 30 checks (not collected by `pytest teams/05-architecture`) and the runner, which patches a scratch copy |
| `planted_bugs.py`, `planted_bugs_results.txt` | 29 planted bugs and which check caught each (`--planted` rewrites the results file) |
| `inkling2_mini/` | Part A: scripts, tools, summary tables and small JSONs, commands, detailed tables |
| `screen/` | the Mac screen: scripts, configs, a local MPS patch (not proposed), summary files |
| `arithmetic/` | parameter arithmetic per arm; cost arithmetic (not proposed, not requested) |
| `figures/` | `make_figures.py` makes the SVGs from the results files, `figures_check.py` tests them; `svgkit.py` and the fonts come from Team 12's `quant_error/figures` |
| `LOGS.md`, `logs.sha256` | the log tarball: contents, sha256, where it will live, fetch and rebuild commands |
