Sourav Dhar · GitHub @sourav-dhar · Team 12 rotation, for Team 5

# The log tarball: `looped-note-logs-v1.tar.gz`

The README and the summary tables in this folder come from raw records: one line per document and pass count, and one record per run. They are about 8,100 lines, so they are not committed with the note. They are one release asset, built so that every byte can be checked, and **nothing in this folder's tests needs them** (`run_checks.sh`, the planted bugs and `figures_check.py` run without it; the first two were run with the tarball absent). Five scripts turn the logs back into the summaries. If TSAI prefers any part of the log in the repository, or none of it, I will change it.

## Where it lives

| | |
|---|---|
| asset | `looped-note-logs-v1.tar.gz`, 71987 bytes |
| sha256 | `a71f1dc11200f7c53033fd4a16137221269c768f657ef0f939bbe030035c1c35` |
| release | GitHub release on `sourav-dhar/era-v5-lab`, tag `looped-note-logs-v1` (not created yet; it will be created after the pull request is approved) |
| URL | `https://github.com/sourav-dhar/era-v5-lab/releases/download/looped-note-logs-v1/looped-note-logs-v1.tar.gz` |
| members | 35 files, paths relative to this folder, so extracting it here puts each file back where the scripts read it |

## Fetch, check, rebuild

From the root of a checkout of this branch (Python with numpy; torch for `arm_arith.py`; fonttools and brotli for the figures):

```
L=teams/05-architecture/lab5/looped
WORK=<scratch dir outside the repository>
URL=https://github.com/sourav-dhar/era-v5-lab/releases/download/looped-note-logs-v1/looped-note-logs-v1.tar.gz

# fetch and check the tarball, then its members
curl -fL -o $WORK/looped-note-logs-v1.tar.gz $URL
echo "a71f1dc11200f7c53033fd4a16137221269c768f657ef0f939bbe030035c1c35  $WORK/looped-note-logs-v1.tar.gz" | shasum -a 256 -c -
tar -xzf $WORK/looped-note-logs-v1.tar.gz -C $L
(cd $L && shasum -a 256 -c logs.sha256)            # 35 lines, all OK

# the 180-document subset (held-out text, not committed); only a1_extra_stats.py reads it
python $L/inkling2_mini/prep_data.py --bytes-per-slice 36000 --out $WORK/a1_subset.tsv --manifest $WORK/a1_subset_manifest.json
shasum -a 256 $WORK/a1_subset.tsv                  # 05cff6902a1874862deef26e28db1cc01be03f05f52c5076c7a139eb585b7e61

# rebuild every summary (CPU, seconds); each overwrites the committed file with the same bytes
python $L/inkling2_mini/make_report.py --results $L/inkling2_mini/results
python $L/inkling2_mini/make_followup_report.py --results $L/inkling2_mini/results
python $L/inkling2_mini/a1_extra_stats.py --results $L/inkling2_mini/results --data $WORK/a1_subset.tsv
python $L/screen/build_summary.py $L/screen/results
python $L/arithmetic/arm_arith.py teams/05-architecture/harness --experts 16 --json $L/arithmetic/arm_arith_e16_r16.json
python $L/arithmetic/arm_arith.py teams/05-architecture/harness --experts 7 --json $L/arithmetic/arm_arith_e7_r16.json
python $L/figures/make_figures.py                  # the SVGs, from the rebuilt JSONs

git status --short -- $L | grep -v '^??'           # empty: the rebuilt files equal the committed ones
```

The extracted log files show as untracked in `git status` (they are not meant to be committed); the summaries must show no change. `$WORK/a1_subset_manifest.json` has the same content as `inkling2_mini/results/a1_subset_manifest.json` with two keys in another order.

## What rebuilds what

| script | reads (from the tarball unless marked) | writes (committed) |
|---|---|---|
| `inkling2_mini/make_report.py` | `a1_perdoc_passes{1..6}.jsonl`, `a2_speed_memory.json` | `summary_tables.md`, `summary_tables.json` |
| `inkling2_mini/make_followup_report.py` | `a1_`, `v1_` and `n1_perdoc_passes*.jsonl`, `v1_pass8_failed.meta.json` | `summary_followups.md`, `followups_numbers.json` |
| `inkling2_mini/a1_extra_stats.py` | `a1_`, `v1_` per-document files, `a2_speed_memory.json`, the TSV from `prep_data.py` (repository) | `a1_extra_stats.md`, `a1_extra_stats.json` |
| `screen/build_summary.py` | `screen/results/{R,AR,IM}.json` | `screen/results/summary.md`, `summary.json` |
| `arithmetic/arm_arith.py` | nothing (arithmetic; imports the harness of the repository) | `arm_arith_e16_r16.json`, `arm_arith_e7_r16.json` |
| `figures/make_figures.py` | the committed summary JSONs and `logs.sha256` | the ten SVGs |

The summary JSONs are written with the top levels indented and one line below that. Against the first version of this note they hold the same numbers; `summary_tables.json` no longer repeats the raw llama.cpp log lines (they stay in `a2_speed_memory.json`).

## The 35 files

sha256 of each file as stored in the tarball (the same list is `logs.sha256`, in `shasum` format). Numbers only: ids, losses, times and sizes; no held-out text and no local paths.

| file | bytes | sha256 | what it is |
|---|---|---|---|
| `inkling2_mini/results/a1_loss_per_pass.json` | 27500 | `36fdf66f736dc658e51ac391e3cc128d6287f907dce000fab4e93eacfe38ad6f` | A1 run record: per slice and pass count totals, commands, wall time |
| `inkling2_mini/results/a1_perdoc_passes1.jsonl` | 28034 | `0fb0b9c5a95935bec49959ba93cf1fc3c8a5c5fef860a5836706ecff3626066d` | released IQ4_NL, 1 pass: one line per document, NLL to 6 digits, last line the run summary |
| `inkling2_mini/results/a1_perdoc_passes2.jsonl` | 28027 | `3e3c5b8702fba97f195e2ccb95402a3afafbc92b68389f48fab6892934854908` | released IQ4_NL, 2 passes: one line per document, NLL to 6 digits, last line the run summary |
| `inkling2_mini/results/a1_perdoc_passes3.jsonl` | 28030 | `4310c59a5df3108dae9e883e078741c13c5a0aff3d774dfb79de11b6914420af` | released IQ4_NL, 3 passes: one line per document, NLL to 6 digits, last line the run summary |
| `inkling2_mini/results/a1_perdoc_passes4.jsonl` | 28033 | `facbda3f277abdae98a7a9fa7e828bf6770f7880dbd46ecaf83d645515a402e7` | released IQ4_NL, 4 passes: one line per document, NLL to 6 digits, last line the run summary |
| `inkling2_mini/results/a1_perdoc_passes5.jsonl` | 28042 | `a3c3d1c594b767cc4b82282b3bc463f86d5f9704a603c4dbc7aeeae9e8bd0a23` | released IQ4_NL, 5 passes: one line per document, NLL to 6 digits, last line the run summary |
| `inkling2_mini/results/a1_perdoc_passes6.jsonl` | 28040 | `368f086991cdbe2ac8c35d8fb9dcb5ffb2be708253265f8b95d6cae15de632bd` | released IQ4_NL, 6 passes: one line per document, NLL to 6 digits, last line the run summary |
| `inkling2_mini/results/a1_perdoc_passesbase.jsonl` | 28030 | `2cb25db214779d89201725760ff7f15f768ce8a5e090a5ec8d909a8ee6f1d811` | released IQ4_NL, no override (the file's own setting): one line per document, NLL to 6 digits, last line the run summary |
| `inkling2_mini/results/a1_sanity_hp_3.jsonl` | 6715 | `d274469aee886519b44fe83f6917c53a1ddd3b4df4ebcea475c4e666a407b7b4` | first 40 documents at 17 digits, with the 3-pass override |
| `inkling2_mini/results/a1_sanity_hp_base.jsonl` | 6721 | `0210b69d3f4cdd4febe707bfec1dbcc80183c903f7efa4a7335428b75752f9f0` | first 40 documents at 17 digits, without an override |
| `inkling2_mini/results/a2_speed_memory.json` | 14710 | `704889c34069773982a247759f83e2e89bea21ebbaf9949dca360d64b9414ad0` | A2 run record: 3 repetitions of pp512 and tg128 per pass count, llama.cpp buffer log lines, memory |
| `inkling2_mini/results/n1_perdoc_passes1.jsonl` | 30038 | `502c216c66bc98be62b84eabf81c50f10013329dd897565ed61375be79428874` | NVFP4 file, 1 pass: one line per document, NLL to 17 digits |
| `inkling2_mini/results/n1_perdoc_passes1.jsonl.meta.json` | 370 | `693d8a3210ecc7b869b1caf5a40544579acb890b96b5d4ab9da85c4456c19a6f` | command and wall time of the run above |
| `inkling2_mini/results/n1_perdoc_passes3.jsonl` | 30028 | `d95fc23e2a2d298c213513c9c4defcadca286a45de1daffcd17f00172776dabf` | NVFP4 file, 3 passes: one line per document, NLL to 17 digits |
| `inkling2_mini/results/n1_perdoc_passes3.jsonl.meta.json` | 313 | `6b91d8f80b1e0f2538f9eef1b285f922ca8c783c7084d05470fc7015fb3a7726` | command and wall time of the run above |
| `inkling2_mini/results/n1_perdoc_passes6.jsonl` | 30034 | `380085e3cdab86dbbaceecca2ae60b3ffadab5bc469fdec96ef55e6be169086a` | NVFP4 file, 6 passes: one line per document, NLL to 17 digits |
| `inkling2_mini/results/n1_perdoc_passes6.jsonl.meta.json` | 313 | `e86e31aae7098e6d165542b528ac5af086b08390371a53dd6d6dd53ce9977198` | command and wall time of the run above |
| `inkling2_mini/results/v1_pass8_failed.meta.json` | 323 | `34ed354c9bc5e650e94967716a66ae77f5454a46f03f0e9d5ba7ef5509b5e70b` | the 8-pass attempt on the variable-loop model, which aborted while building the graph |
| `inkling2_mini/results/v1_perdoc_passes1.jsonl` | 30033 | `9492dd77e44fa2987b7562374112402a1db9d40dba51d67c621b5b7cd1041231` | variable-loop model, 1 pass: one line per document, NLL to 17 digits |
| `inkling2_mini/results/v1_perdoc_passes1.jsonl.meta.json` | 324 | `fc311672a441e7d520eb501a2ef05163b9b3c1963466371a127aa1b3653809c9` | command and wall time of the run above |
| `inkling2_mini/results/v1_perdoc_passes2.jsonl` | 30040 | `b1166fae2422beef575ecafa92e76d57df233d3a6d18622e8b1b022ec9939c7c` | variable-loop model, 2 passes: one line per document, NLL to 17 digits |
| `inkling2_mini/results/v1_perdoc_passes2.jsonl.meta.json` | 324 | `7ac12c91be91168ecf9027d7c7758026d9bc01a7dfa000f8ebbd3e338ced9b1e` | command and wall time of the run above |
| `inkling2_mini/results/v1_perdoc_passes3.jsonl` | 30042 | `1e17bdcd7b4e401e5787cd12dada6d68cd79d46c6d24ad87b1753653b441c930` | variable-loop model, 3 passes: one line per document, NLL to 17 digits |
| `inkling2_mini/results/v1_perdoc_passes3.jsonl.meta.json` | 324 | `6f9731e3778a2c6f42c46bfef196643a33936df42703794c9612235bb8e2123d` | command and wall time of the run above |
| `inkling2_mini/results/v1_perdoc_passes4.jsonl` | 30035 | `93f15daf8eca72afe06e3b67eaf75f97db5ea5424e1cdfc2ad0384c02e66f956` | variable-loop model, 4 passes: one line per document, NLL to 17 digits |
| `inkling2_mini/results/v1_perdoc_passes4.jsonl.meta.json` | 324 | `53db2dd0f2beebf5732eaa1deb39ae34e801099c7315f25f868b540af27e3b1d` | command and wall time of the run above |
| `inkling2_mini/results/v1_perdoc_passes5.jsonl` | 30045 | `785384a23c0df13e94f7adc171222ec01a6712f1ec84e995e8757babe95de737` | variable-loop model, 5 passes: one line per document, NLL to 17 digits |
| `inkling2_mini/results/v1_perdoc_passes5.jsonl.meta.json` | 324 | `2d694bfe8f313b47bd3da77ab74edc3812059b5b9a1004a4d97fe38610aa7dc0` | command and wall time of the run above |
| `inkling2_mini/results/v1_perdoc_passes6.jsonl` | 30037 | `753a6b56178c05f3f8e4a74fc5f83aef756a4970f54de6257a9ea5d2f4cc8182` | variable-loop model, 6 passes: one line per document, NLL to 17 digits |
| `inkling2_mini/results/v1_perdoc_passes6.jsonl.meta.json` | 324 | `6448074719edc8047a22c6afbd7e014fb61881b7b1446342b74729a7556916f9` | command and wall time of the run above |
| `inkling2_mini/results/v1_perdoc_passesbase.jsonl` | 30042 | `5dc6a0313af39dfa73997a93818a85852ce9083bad85745ec6d4568bf6971c31` | variable-loop model, no override: one line per document, NLL to 17 digits |
| `inkling2_mini/results/v1_perdoc_passesbase.jsonl.meta.json` | 276 | `1904d3954c9352d97a869478099ed48c9b07849ae8d1ad6402360570d2f3148f` | command and wall time of the run above |
| `screen/results/AR.json` | 11442 | `5cd3fd9739781c5fae91b055a45f494159f45f9fcd4b7a8e1320e89e34b6739c` | early screen, arm AR: per-step records (loss, held-out evals, gradient norm, timing, expert load, loop telemetry) |
| `screen/results/IM.json` | 43770 | `fe304edbdc25a46ce6dde9140a1442b9e3cfa9968b5145bfe74785845fc80328` | early screen, arm IM: per-step records (loss, held-out evals, gradient norm, timing, expert load, loop telemetry) |
| `screen/results/R.json` | 11367 | `82b61bd9fab1a1f46bb16b190e87e73aa1fe05b181bd7107c145b3cec4ddd158` | early screen, arm R: per-step records (loss, held-out evals, gradient norm, timing, expert load, loop telemetry) |

## How the tarball was built

Sorted entries, a fixed modification time, no owner names, `gzip -n`, so that the same files give the same bytes on the same tar. Made with macOS `bsdtar` 3.5.3 from a staging copy of the 35 files (the member list is the second column of `logs.sha256`); these commands were rerun from the extracted tarball and gave the same sha256:

```
cd <staging dir holding the 35 files>          # the list goes one level up, outside the staged files
find . -type f | sed 's|^\./||' | LC_ALL=C sort > ../list.txt
xargs -I{} env TZ=UTC touch -t 202601010000.00 {} < ../list.txt
COPYFILE_DISABLE=1 tar --no-xattrs --no-mac-metadata --format ustar --uid 0 --gid 0 --uname root --gname root -cf - -T ../list.txt | gzip -n -9 > ../looped-note-logs-v1.tar.gz
```

The uploaded file's sha256 above is the reference; another `tar` may order or pad differently and give other bytes from the same files, which is why the members have their own sha256 list. All 35 members equal the files that were in the first commit of this pull request (`3d11ab2b`) byte for byte.
