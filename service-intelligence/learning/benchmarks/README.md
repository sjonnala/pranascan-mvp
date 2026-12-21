# Public-dataset benchmarks

Turns a public rPPG dataset into the eval kit's manifest and scores PranaScan on it. Weekend 1
of the benchmark plan: UBFC-rPPG Dataset 2 (42 subjects, webcam, finger-PPG reference).

**Data stays out of the repo.** Everything lives under `PRANASCAN_DATA_ROOT` (for example
`~/rppg-data` with `raw/`, `derived/`, `runs/`). `build_manifest` and `ubfc_stream` refuse a folder inside
the checkout, and `.gitignore` blocks `*.avi`, `*.mat`, `*.npy` and `rppg-data/`. UBFC has no
licence text and is pinned `bench_only`: commit aggregate scorecards only, never traces,
per-window CSVs or frames.

## Run UBFC-rPPG end to end

```bash
cd service-intelligence
export PRANASCAN_DATA_ROOT=~/rppg-data

# 0. Two environments: the service one (requirements.txt + requirements-dev.txt) for the eval
#    kit, and a small one for MediaPipe extraction (see requirements-extract.txt for why).
python3.11 -m venv ~/.venvs/pranascan && ~/.venvs/pranascan/bin/pip install -r requirements.txt -r requirements-dev.txt
python3.11 -m venv ~/.venvs/rppg-extract && ~/.venvs/rppg-extract/bin/pip install -r learning/benchmarks/requirements-extract.txt

# 1-2. Fetch and extract one video at a time straight from the UBFC Google Drive folder:
#    download a subject, write its traces (a few hundred KB), delete its video, next.
#    Peak disk is about one video; a rerun skips finished subjects. Needs gdown.
~/.venvs/rppg-extract/bin/pip install "gdown>=5.2"
~/.venvs/rppg-extract/bin/python -m learning.benchmarks.ubfc_stream \
    --drive-folder-id <folder id from the UBFC page's Drive link> --subjects subject1,subject3
~/.venvs/rppg-extract/bin/python -m learning.benchmarks.ubfc_stream --drive-folder-id <same id>

#    Or, with DATASET_2 already on disk under $PRANASCAN_DATA_ROOT/raw/ubfc/
#    (subjectN/vid.avi + subjectN/ground_truth.txt):
~/.venvs/rppg-extract/bin/python -m learning.benchmarks.build_manifest ubfc   # add --delete-videos to free space

# 3. Check clocks: lag between the contact PPG and the face signal, flagged if the waveform
#    lag and the windowed-HR lag both exceed 1 s.
~/.venvs/pranascan/bin/python -m learning.benchmarks.align_check \
    --manifest $PRANASCAN_DATA_ROOT/derived/ubfc/manifest.json --write-filtered

# 4. Score five methods, the production path and the four rPPG-Toolbox ports (*_tb);
#    gate on the production path.
~/.venvs/pranascan/bin/python -m learning.eval_kit.eval_runner \
    --manifest $PRANASCAN_DATA_ROOT/derived/ubfc/manifest_aligned.json \
    --methods green,chrom,pos,ica,pbv_i30,prod_pos,green_tb,ica_tb,pos_tb,chrom_tb \
    --candidate prod_pos \
    --mae-max 5 --group-mae-max 5 --output-dir $PRANASCAN_DATA_ROOT/runs/ubfc-v1

# 5. Tables for the PR: the rPPG-Toolbox comparison first (report.py reads its JSON), then
#    PranaScan results.
~/.venvs/pranascan/bin/python -m learning.benchmarks.toolbox_protocol \
    --manifest $PRANASCAN_DATA_ROOT/derived/ubfc/manifest_aligned.json \
    --run-dir $PRANASCAN_DATA_ROOT/runs/ubfc-v1
~/.venvs/pranascan/bin/python -m learning.benchmarks.report --run-dir $PRANASCAN_DATA_ROOT/runs/ubfc-v1 \
    --extraction-report $PRANASCAN_DATA_ROOT/derived/ubfc/extraction_report.json \
    --toolbox-comparison $PRANASCAN_DATA_ROOT/runs/ubfc-v1/toolbox_comparison.json
```

`green`, `ica`, `chrom` and `pos` use the production HR path (sub-harmonic frequency pick, then
peak intervals). `green_tb`, `ica_tb`, `chrom_tb` and `pos_tb` are rPPG-Toolbox's own GREEN,
ICA_POH (with JADE), CHROME_DEHAAN and POS_WANG plus its FFT HR, ported from commit b7500b8
(`learning/eval_kit/toolbox_baselines.py`); they are the rows to read next to Table 7.

The release gate exits 1 on UBFC by design: the dataset has no skin-type labels, so the parity
gates read "insufficient evidence" rather than pass.

## Files

| File | Job |
|---|---|
| `adapters/ubfc.py` | Finds `subjectN/` folders; parses `ground_truth.txt` (row 1 PPG, row 2 oximeter HR, row 3 time in s) and repairs repeated timestamps (see below); capture and reference metadata |
| `ubfc_stream.py` | Lists the UBFC Drive folder and runs download, extract, delete per subject, so the whole dataset never sits on disk |
| `build_manifest.py` | Per session: three patch traces plus a fused one, reference CSV on the video's clock, waveform and oximeter-HR CSVs, `extraction_report.json` (frames read, face loss, ground-truth length vs frames, reference vs oximeter HR) |
| `align_check.py` | Lag between the production POS waveform and the contact PPG, checked against a windowed-HR lag that cannot alias to a neighbouring beat (`lag_over_limit` needs both past 1 s); reference vs oximeter HR; writes `manifest_aligned.json` without flagged sessions |
| `report.py` | `results.md`: per-method MAE, RMSE, Pearson r, abstention, a per-subject error table, (with `--toolbox-comparison`) the toolbox ports next to Table 7, `pos_tb` vs `prod_pos` and the frequency-picker follow-up, and (with `--extraction-report`) the subjects whose timestamps were repaired |
| `toolbox_protocol.py` | Scores PranaScan's session HR against the rPPG-Toolbox label HR (FFT of the detrended, band-passed PPG) with the toolbox's metric and standard-error formulas, next to the toolbox paper's Table 7 UBFC-rPPG rows, with a paired table of each Table 7 method, its `*_tb` port and PranaScan's own baseline |

## Repeated timestamps in `ground_truth.txt`

9 of the 42 released files repeat a value in the time row (subjects 1, 4, 5, 9, 10, 18, 37, 49
once each; subject46 three times); none goes backwards. `load_ground_truth` moves each repeat to
the midpoint between its neighbours (a run is spread evenly; a repeat at the very end of a file
is placed one median step after the previous sample), so sample counts still equal frame counts.
`extraction_report.json` records `gt_repeated_timestamps` and a
`gt_repeated_timestamps_repaired:N` warning per session, and `results.md` lists them. A file
with more than 5 repeats (`MAX_REPEATED_TIMESTAMPS`) or any backwards step stops the build.

## Tests

`tests/test_benchmarks_ubfc.py` runs on synthetic files in UBFC's formats. The one test marked
`dataset` runs two real subjects and skips unless `PRANASCAN_DATA_ROOT/raw/ubfc` exists:

```bash
python -m pytest tests/test_benchmarks_ubfc.py -m dataset
```
