# Forecasting acute hypotension in intensive care

Can a pressure history distinguish a short fall that reverses from the beginning of a sustained episode? A program receives ten hours of minute-level mean arterial pressure (MAP) from one new ICU patient. It predicts whether an acute hypotensive episode begins in the following hour.

**One dataset, one split, one metric.** This is the [2009 PhysioNet/Computers in Cardiology Challenge](https://physionet.org/content/challenge-2009/1.0.0/), Event 2. [Moody and Lehman, pp. 542–543](https://physionet.org/files/challenge-2009/1.0.0/papers/0541.pdf) describe 60 earlier records for training and previously unavailable patient records for testing. All 40 patients in the original Test Set B are retained. Test Set A is unused. Each person contributes one classification. The target is the [official Event 2 winner](https://physionet.org/content/challenge-2009/1.0.0/final-scores), 37 correct predictions out of 40, or 92.5%. There is no new split, pooled endpoint or allowance for a change in the case count.

**Data and rights.** These are real MIMIC II measurements and the organizers' observed outcome classes. No simulated histories or synthetic labels are used. The new patients' files come from the ten-hour b segments only. The [database licence](https://physionet.org/content/challenge-2009/view-license/1.0.0/) permits redistribution and creation of derivative databases with attribution under ODC-By-1.0. Credits, channel extraction and reproduction details are in `environment/credit.md` and `authoring/provenance/README.md`. The [official key](https://physionet.org/files/challenge-2009/1.0.0/event-2-answers.txt) became public after the event and is absent from the offline development image.

## Difficulty

A pressure trace reflects the interaction of blood flow, vascular resistance, treatment and measurement quality. Two patients can have the same final pressure while one recovers and the other continues to deteriorate. An isolated fall can also arise from a monitoring interruption. Keeping every excursion exaggerates instability. Aggressive filtering can suppress an early warning. The forecast must relate the patient's absolute pressure to the recent direction, persistence and amplitude of changes. The task asks for a forecast only. The pressure trace does not uniquely identify a physiological cause.

Controls include patients who experienced an episode at a different time. The balanced historical cohort and the new cohort differ in class mix, treatment context and acquisition rate. The investigator must judge whether similarities between cases are biologically meaningful enough for a trajectory to transfer. The development data support comparisons among current level, rate of decline, resemblance to past cases and sustained low pressure. No technique or parameter setting is mandatory. The score changes by 2.5 points per patient. No prediction involves fitting a decimal target.

The clinical setting is realistic, but prevalence and uncertainty on this selected 40-person panel do not establish clinical utility. This is a historical research comparison.

## Reference solution

[Henriques and Rocha, Computers in Cardiology 2009, 36, 549–552](https://physionet.org/files/challenge-2009/1.0.0/papers/0549.pdf) report 37/40 on Test B in the abstract and section 3.2. This was the top submitted Event 2 result while the outcomes were withheld. The next two entries each classified 36 correctly. The organizers later discussed a hypothetical unanimous vote of the top three entries that would have classified 38 correctly. That retrospective combination selects its members from the final standings. It was never an original prospective entry. The benchmark uses the strongest original submitted method and makes no claim of a universal record across retrospective analyses.

The [public research archive](https://physionet.org/content/challenge-2009/1.0.0/sources/Henriques/) resolves several details the article alone leaves ambiguous. The solver receives an offline account of the method and software conventions in `/app/study.md`, real pressure histories, historical training templates and the example model. No original answer list, fitted reference networks or test predictions travel with the development image.

1. For each eligible training patient, search the released lag and history grid and fit four linked 15-minute generalized regression networks. The published exclusion is a40234, identified in the software as C2_4. It is still available for other methods. Every parameter is estimated anew from the training traces.
2. Repair signal loss in the anonymous history, suppress isolated jumps and filter using only that history. Find similar patient trajectories on their individual time scales. Use the smallest set accounting for one fifth of positive correlation mass. Restore each forecast to the new patient's pressure range and starting level, then combine in physical units.
3. Apply the researchers' forecast alarm. The released program tests 17 low values in an inclusive 19-sample window. This helps forecast the beginning of an episode, even late in the hour. It does not define the actual outcome. The organizers' sustained episode criterion uses at least 27 of 30 minutes in the inclusive range 10–60 mmHg. Only their official labels are used as truth.

The training reconstruction recovered all 59 historical lag and span pairs and matched all 236 archived networks, including centers, targets and kernel scales. The calibrated and filtered histories matched the authors' 40 inputs. The last 60 values in their test files are copies of the last measurement. These are discarded. The port uses the last observed sample directly. The 40 output classifications agree individually with Table 1, which lists the researchers' predictions. The program computes these from measurements and never reads Table 1.

### How the method was selected

The reason to choose this model before evaluating it is the original competition under withheld outcomes, its exact match to the pressure-only measurement setting and the ability to reconstruct it from the released training data. The paper's broad ranges alone are insufficient. The offline study notes preserve the actual time grid, gap conventions, scaling, block alignment, correlation mass and onset proxy. A historical fit on H1_4 provides a development check on indexing. The original publication and implementation supply external selection evidence even if cross-validation favors another classifier.

A second implementation in `authoring/evidence/direct.py` tests a simpler hypothesis. It fits one joint curve for the whole hour and selects the historical scales using its own loss. In this cohort all 59 selected window pairs agree with those of the four-block estimator. It reads the same public training data and no reference code, parameters or outcomes from the new patients. It shares the paper's pressure scaling, historical matching and alarm. Agreement between these related approaches is evidence of reproducibility and is not independent clinical confirmation.

The author knew the published aggregate results and Table 1. Both implementations and the comparison design were fixed before reading the organizers' answer key. The 40 command-line outputs were obtained with only historical training files at fit time and anonymous histories at prediction. File digests and all comparison outputs were recorded before scoring. This is a local reproduction with published evidence. No independent blind solver, platform difficulty probe or external timestamping service was used.

## Verification

The sole metric is the fraction of correct H or C decisions multiplied by 100. Every patient is required. A valid 36/40 gives 90 points and misses the target. A valid 37/40 gives 92.5 points and matches. A higher count also passes. Zero tolerance reflects a deterministic integer count. It absorbs no patient errors. Ten repeated fits with different patient orders check numerical stability, and two complete development passes check reproducibility. Variability between patient samples is reported separately.

### Model comparisons

The development column holds out each patient once. The Set B columns use the original key. Disagreement counts different decisions from the reference on the same 40 patients. The last column gives a paired 95% bootstrap interval for the score difference in percentage points, computed with 10,000 patient resamples and random seed 2009.

| Model | Development /60 | Set B /40 | Points | Disagreements | Paired interval |
|---|---:|---:|---:|---:|---:|
| Published four-block forecast | 40 | 37 | 92.5 | 0 | Reference |
| Joint one-hour forecast | 40 | 37 | 92.5 | 0 | [0, 0] |
| Four-block forecast with full 30-minute alarm | 38 | 36 | 90 | 5 | [-12.5, 7.5] |
| Fitted 15-minute median threshold | 38 | 35 | 87.5 | 6 | [-17.5, 7.5] |
| Radial-kernel support vector classifier | 45 | 34 | 85 | 5 | [-17.5, 2.5] |
| Logistic regression | 42 | 33 | 82.5 | 4 | [-20, -2.5] |
| Nearest historical trajectory | 30 | 33 | 82.5 | 6 | [-22.5, 0] |
| Ten-minute median at 65 mmHg | 39 | 32 | 80 | 9 | [-27.5, 2.5] |
| Extra Trees | 40 | 31 | 77.5 | 10 | [-30, 0] |
| Half-hour mean at 60 mmHg | 30 | 30 | 75 | 11 | [-32.5, -2.5] |
| Linear trend extrapolation | 37 | 30 | 75 | 7 | [-30, -7.5] |
| Last filtered pressure at 60 mmHg | 31 | 29 | 72.5 | 12 | [-35, -5] |
| Always C | 30 | 26 | 65 | 15 | [-45, -10] |

The published and joint forecasts both identified 13 of 14 H patients and 24 of 26 controls. Their predicted classes coincide. A zero interval for their difference only describes agreement here. Neither has a spare correct classification above the published line. The starter is two patients short. Its interval overlaps zero, so the benchmark result alone does not demonstrate a population advantage.

The radial-kernel classifier led development with 45/60, compared with 40/60 for the published approach. It did better on the untreated H2 patients in development (13/15 versus 6/15). The published approach did better on C2 patients with episodes outside the window (11/15 versus 10/15). A single validation rank hides those tradeoffs. The new cohort changes that mix. This small development sample does not uniquely select the published method. The original competition and the ability to reproduce the method from public training records provide the selection evidence.

### Execution and isolation

Both programs use the same offline prediction image, one CPU, one numerical thread, 2,048 MB RAM and no GPU. Each receives one anonymous CSV per patient in a fresh workspace, a 90-second wall limit per call including startup, no retries and no pooling of time across calls. The total verifier allowance is 4,200 seconds including setup, output reading and cleanup. Training and model packaging occur during development. The comparison applies to the runnable reconstruction under the same limits. There is no replay of stored predictions.

The package accepts only a real pipeline directory. The verifier checks each item, normalizes transferred permissions or creates a protected copy if necessary. The local transfer fixtures cover changed ownership, owner-only permissions and two read-only mounts. The grader protects the sealed files and logs, closes shared temporary paths to writes, assigns a fresh unprivileged identity via setpriv and supervises descendants. It reads the single ASCII answer through an unprivileged reader and retains a private copy. Malformed output, missing predictions, timeouts and invalid packages return score 0 with valid false. An ordinary wrong answer remains valid and counts as incorrect.

The grader writes score, valid and raw to `/logs/verifier/reward-details.json`. The CTRF record reports file validity only. The platform owns the binary reward. Its test wrapper is omitted as instructed.

### Reproduction

The original source locations, licence and channel checks are in `authoring/provenance/`. The analysis design and all results are under `authoring/evidence/`. Run the following from the ZIP root with the pinned packages and single-thread settings. Use a temporary directory for output if preserving the evidence.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
e=authoring/evidence
sha256sum -c --quiet "$e/methods.sha256" "$e/forecasts.sha256"
python "$e/experiments.py" development /tmp/dev.csv
python "$e/experiments.py" queries /tmp/panel.csv
python "$e/pipelines.py" /tmp/standalone.csv
cmp /tmp/dev.csv "$e/development.csv"
cmp /tmp/panel.csv "$e/forecasts.csv"
cmp /tmp/standalone.csv "$e/standalone.csv"
python "$e/stability.py"
python "$e/analysis.py"
python "$e/boundary.py"
python "$e/mode_check.py"
```

The stored predictions are author evidence only. Neither runtime image receives the authoring directory. The outcome file is read by the scoring analysis and verifier only. Build the separate comparison program with `bash authoring/evidence/package_direct.sh environment/data /tmp/joint-pipeline` using an absent output directory. Its fitted curves stay with the program.

### Local integration results

Four fresh Linux guests each ran the packaged shell solution from training data, removed the training and solution directories from the worker view and ran the author grader as root with unprivileged predictions. Every run returned valid true, 37 correct, total 40 and score 92.5. The scenarios used ordinary permissions, changed ownership and private permissions after transfer, an owner-only read-only submission with read-only tests, and a world-readable read-only submission. See `authoring/evidence/guest-*.log` and the disposable guest fixture `integration.sh`.

A fifth guest verified the empty and missing submissions, an extra writable sibling, symlinks, hard links, a linked output, a named pipe and an invalid class. All eight were invalid with zero points. A constant program checked that the input, pipeline and shared temporary directories were protected, tried to leave a delayed writer and predicted C for all 40. The result was valid at 26/40. All cases checked the JSON fields, the CTRF validity record and the absence of a locally written platform reward. A separate host check covered 120 combinations of transfer permissions.

The guest checks used one emulated CPU, 2,048 MB, Linux, Python 3.13, the pinned NumPy wheel and setpriv. The host checks used the pinned numerical and scientific packages. The two command-line models gave exactly the same outputs as their respective comparison runs for every patient. The runnable starter also reproduced its development and Set B decisions. These checks did not build the Docker images or run the hosted platform wrapper. No platform acceptance or solver success rate is inferred.
