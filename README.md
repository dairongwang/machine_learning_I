# Stride transfer

Infer the force carried by the lateral gastrocnemius tendon during level running and obstacle encounters. The only fitting trial is a slow run on a level treadmill. The target is the **Bird 1, LG, NN-r01** row of Table 1 in [Athanasiadou, Daley and Koelewijn (2025)](https://doi.org/10.1242/jeb.250268).

| Decision | Value |
| --- | --- |
| Published median R² | 0.76, equivalent to 76.0000 points |
| Score from the ten released networks | 75.9414 |
| Tolerance | 1.0548 points |
| Rule | Strictly greater than 77.0548 after rounding |
| Data available to fitters | 178,630 training observations and 44,658 validation observations from r01 |
| Held-out measurements | 2,544,753 observations across the 12 complete trials r02 through r13 |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the [v2 data and fitted weights](https://doi.org/10.5281/zenodo.15968637) |

## Difficulty

A muscle can shorten as the bird propels itself or lengthen while it absorbs a landing. Electrical activity is an imperfect proxy for recruitment. Passive tension, shortening velocity and the load history of the tendon all matter. In the one public gait, length, velocity and activation trace a narrow path together. A model can locate the bird within that gait without learning a force law that survives a change in speed or foot placement. At prediction time it has no gait label, step phase or previous sample.

The training record covers level running at 1.8 m/s. The other conditions combine 1.8, 3.8 and 4.5 m/s with level ground and 5 or 7 cm obstacles. The authors' trial assignments and all observations within each trial are preserved. This is transfer across conditions in one bird. It cannot establish generalization to a new animal.

**Measured distribution shift.** Every development sample lies within the three marginal training ranges. Depending on the held-out trial, 15.2114% to 58.7537% of samples fall outside at least one range. Even within a Euclidean distance of 0.1 in training-standardized coordinates, the median absolute difference in normalized force from a nearest training sample rises from 0.0011 in development to 0.0020–0.0061 in the other recordings. The diagnostic queries every fortieth sample. This is consistent with a changed input–force relationship. Sensor noise, residual differences between matched inputs and unobserved history can also contribute. It does not identify a unique causal mechanism.

**Standard methods.** The study's six-parameter Hill law combines separate force–length and force–velocity curves with activation and a passive spring. We evaluated the published parameters and independently fitted a constrained version with ten initializations using training data only. Different parameter vectors can give almost identical errors. In fits 0 and 2, passive stiffness was 2.4585 and 1.8403 and slack length was 1.4389 and 1.3100, yet their training results differed by 0.0001 points. Other starts ended in a different region. This documents weak identification and sensitivity to starting values. It does not prove that all solutions are isolated minima.

The table shows 100 times median R² before flooring, so failures worse than a trial mean remain visible. Negative final scores become zero. The first group of controls uses the full scoring cases and the same pointwise inputs. Tree, cubic, constrained Hill and generic neural fits use every twentieth training row to reduce temporal redundancy. Their direct numerical diagnostics are separate from the runnable pipeline checks below.

| Method | Development | Held out |
| --- | ---: | ---: |
| Constant training mean | −0.2577 | −1.4711 |
| Fixed activation proxy | 36.7957 | −90.9295 |
| Published Hill-r01 | 55.7079 | −4.8524 |
| Constrained Hill refit, ten starts | 12.9559 | −45.1444 |
| Cubic ridge regression | 89.3907 | −42.9190 |
| Feedforward regression, ten starts | 89.9094 | 63.3919 |
| Histogram gradient boosting | 90.5280 | 60.9053 |
| Extra trees, three starts | 90.3860 | 66.7905 |
| Released NN-r01, ten fits | 90.4556 | 75.9414 |

Boosting appears to improve on the published model during development, then loses over 15 points to it on the other trials. The packaged least-squares starter scored 64.9794 on development and 40.5747 on the held-out trials. The tests do not establish that every conventional method fails.

## Reference solution

**Why this comparison.** NN-r01 is the strongest published nonlinear result identified for these inputs, this training trial, this muscle and these held-out recordings. Hill-r01 has a reported median R² of −0.05. NN-r12 scores 0.78 for this bird and muscle, but trains on a fast 7 cm obstacle trial and holds out a different trial. The multiple-bird networks use different training information. Results from those designs would set a mismatched target.

The authors ran ten stochastic neural-network searches with up to 60 objective evaluations each. The fitted networks were deposited with the data. `solution/solve.sh` installs a runnable export of all ten networks, including their transformations and learned weights. The verifier computes fresh predictions for every observation. There are no saved predictions, trial lookups or target values in that pipeline. The MATLAB training script initializes a single random stream once before ten repetitions. The deposit therefore gives ten realized fits, with no list of ten independent training seeds.

**Scientific feasibility test.** The private example in `authoring/evidence/train.py` reads only `train.npz`. It tests the hypothesis that faster cycles increase velocity and recruitment together without requiring a larger excursion. For every thirtieth training row it draws a multiplier g uniformly between 1 and the square root of 4.5/1.8. A second training row preserves length, scales velocity and activation by g, and maps measured force F to `0.01 + (F - 0.01) sqrt(g)`. The offset represents a small background load. The half-power is intermediate between unchanged active load and proportional recruitment on a log scale. These are hypotheses for regularizing extrapolation, not measurements of the underlying physiology. The added rows exist only during fitting. Every evaluation value is a real measurement.

The model rescales length, velocity and activation by 0.14, 2 and 0.35 after centering length at one. It learns 160 centers by k-means and a ridge-regularized Gaussian radial basis expansion of width 0.6. The fixed version uses a ridge penalty of 0.1. All methods receive the same single observation during prediction.

**Matched comparisons.** Each row below uses the same three fitting seeds, 10–12, and the same representation and regularization. Changing the velocity alone gives the best development score and misses the pass line by over seven points. Coupling velocity and activation while forcing proportional tension also falls short.

| Transfer assumption | Development | Held out |
| --- | ---: | ---: |
| No change to training rows | 89.9369 | 60.4849 |
| Multiply activation alone | 88.7686 | 54.9718 |
| Multiply velocity alone | 92.6483 | 69.6052 |
| Couple both and shorten the fascicle | 90.3271 | 76.4791 |
| Couple both and preserve force | 89.6885 | 76.5934 |
| Couple both and scale active force proportionally | 90.1023 | 76.0936 |
| Couple both, preserve length and scale active force sublinearly | 90.2612 | 77.7823 |

**Scope of the evidence.** During authoring, we compared several published conditions and inspected exploratory transfer scores on subsampled held-out data for competing hypotheses. This informed the choice of experiment and which hypothesis to report. No held-out forces enter the fitting code, the regularization search or the solver image. The later public-only search tests a fixed family with fresh seeds. It cannot turn that earlier exploration into a blind independent discovery. Repeated fits measure training stability on these same trials. A new cohort would be needed to test the physiological hypothesis independently.

## Verification

**Ground truth and aggregation.** The target is the processed tendon-buckle measurement from [Daley, Koelewijn and Athanasiadou, version 2](https://doi.org/10.5281/zenodo.15968637). [Provenance](authoring/provenance/README.md) records preprocessing, source files, checksums, transformations and attribution. The paper normalizes activation using an input-only scale from high-speed recordings. That fixed scale is retained in the public signals. No held-out force is used to compute it.

For each of 12 complete trials and each of ten outputs, calculate `1 - sum((y-p)^2) / sum((y-mean(y))^2)`. A single output supplies ten identical columns. Use the median of all 120 values, averaging the two central values. Keep negative values until after aggregation. Multiply by 100, floor at zero and round once to four decimals. No trial weighting by length, lag adjustment or cross-trial pooling of residuals is allowed. Missing, invalid and nonfinite submissions return `valid=false` and zero. A valid negative median returns `valid=true` and zero.

**Tolerance.** The published 0.76 gives 76.0000 points. Its reporting precision contributes a half-unit of 0.5000 points. We estimated one standard error of the aggregate over randomized fits with a block bootstrap. Draw ten fit columns with replacement, keeping all twelve trials within each column, then recompute the median. The sample standard deviation of 10,000 such medians with NumPy seed 2025 is 1.0548 points. Use the larger of that error and the rounding half-unit, without adding them or taking the largest seed result. Repeating the bootstrap with seeds 0–9 gives 1.0416–1.0675. These are resampling seeds. The uncertainty concerns the original ten network searches on the fixed test cases, not independent samples of animal populations. This procedure avoids treating adjacent time samples as independent replicates.

The oracle differs from the paper by 0.0586 points, within tolerance. The beat rule uses the published 76.0000 plus the measured margin. Boundary tests reject 77.0548 and accept 77.0549. Four individual released fits have trial medians above the cutoff. The published row aggregates all ten. Choosing a winning fit after seeing its held-out score would give optimistic evidence. The solver has no released weights or trial labels.

**Equal prediction budgets.** Both pipelines receive the same read-only three-channel signature, numerical library and one shell invocation. Each exports a data-only function of a single row. A separate numerical worker applies it to all recorded triples. No submitted code sees the time series, file order, trial identity or labels. This preserves the study's instantaneous prediction protocol. The library supports dense and radial basis layers, comparisons, smooth operations and vector arithmetic. A solver must express its function in that library's supported operations. All limits are in [the protocol](environment/protocol.md).

Both have two CPU cores, 4096 MB of memory, 10240 MB of storage, no GPU and the same one-thread numerical defaults. Each gets 180 seconds for export and 900 seconds for the complete inference pass, with no retries. The total verifier budget is 1800 seconds. Prior training, agent development and grader setup are separate. Public development has four CPU cores and 8192 MB. Only the submission directory transfers.

The verifier protects its code, labels and results, drops privileges for submitted code, supervises descendants and reads the new output through an unprivileged file descriptor without following links. The controller fixes the exported bytes before creating any inference inputs. The numerical process has no writable channel back to the function. There are no later submission calls.

### Local results

All runs in this table used Python 3.13, the pinned numerical package versions, the same submission entry point and the same grading code for export, inference and scoring. Timing includes local launch and scoring overhead. Each seed range represents one ten-output submission.

| Pipeline | Fit seeds | Score | Seconds |
| --- | --- | ---: | ---: |
| Original networks | Released fits | 75.9414 | 27.4288 |
| Least squares | Deterministic | 40.5747 | 3.1996 |
| Development-selected neural regression | 100–109 | 70.1856 | 10.4568 |
| Fixed custom model | 10–19 | 77.7823 | 41.5493 |
| Fixed custom model | 20–29 | 77.4403 | 40.8766 |
| Fixed custom model | 30–39 | 77.7824 | 39.5020 |
| Fixed custom model | 40–49 | 77.5615 | 42.8695 |
| Development-selected custom model | 60–69 | 78.0339 | 41.1465 |

The conventional neural search compared two architectures, two activation functions and two penalties. It selected one 32-unit tanh layer and a penalty of 1.0 on median development performance over three seeds. The custom search compared penalties 0.05, 0.1 and 0.2 on seeds 50–52. Development scores of 90.2154, 90.2023 and 90.2029 selected 0.05. Both searches ran with only the public recording mounted as data. Each then produced ten new fits. The selected neural network scored 90.4895 on development, ahead of the selected custom model at 90.2903. On the other recordings the ordering reversed by 7.8483 points. All 50 individual custom trial medians exceeded the cutoff. These are repeated fits on the same data. They give no independent estimate of a solver's success probability.

The local harness used Linux namespaces for UID/GID 65534, read-only input mounts and isolated working paths. The outer controller used local path mappings in place of Docker mounts and a namespace launcher in place of the container's setpriv step. The host did not enforce Docker resource quotas. A second Python 3.12 run agreed on scores and metrics for the reference, starter and four fixed batches. Two reference development runs returned 90.4556 and byte-identical predictions. The fixed custom model also repeated exactly. Missing and empty submissions, linked entry and output files, FIFO output, nonfinite constants, malformed JSON, an invalid graph with a background process, a nonzero exit and a forced timeout all returned invalid with score zero. The timeout test shortened the export limit to one second. A separate identity and read-permission check succeeded.

Full Docker builds, the platform's oracle and empty-submission checks, anti-cheat probe and independent difficulty attempts remain unverified. The design targets are 0/3 screening and 0/8 full-probe solves. The [prior log review](authoring/evidence/review.md) explains why the uploaded log supplies no such counts.

### Reproducing the checks

From the task root, with the pinned numerical packages, these commands rerun the diagnostics. They overwrite their corresponding JSON reports. `calibrate.py` evaluates the supplied reference and fixed custom export twice on development and once on the evaluation trials, checks both boundary cases and repeats the uncertainty analysis.

```bash
python authoring/evidence/calibrate.py
python authoring/evidence/controls.py
python authoring/evidence/sensitivity.py
python authoring/evidence/shift.py
```

To fit fresh parameters in a separate working directory, use the following. Replace 10 by 20, 30 or 40 to repeat a fixed batch. Each generated pipeline can be copied under `/app/submission/pipeline` and graded identically to the reference.

```bash
work=$(mktemp -d)
for name in custom tuned conventional
do
    mkdir -p "$work/$name/pipeline"
    cp authoring/evidence/"$name"/predict.* "$work/$name/pipeline/"
done
python authoring/evidence/train.py environment/data "$work/custom/pipeline" --start 10
python authoring/evidence/tune_public.py environment/data "$work/tuned/pipeline"
python authoring/evidence/mlp_search.py environment/data "$work/conventional/pipeline"
chmod -R a+rX "$work"
```

To check the actual container paths on a Docker host, run the following from the task root in the same shell. Each verifier run prints the result and writes its own `reward-details.json` inside the container.

```bash
docker build -t stride-dev environment
docker build -t stride-verify tests
mkdir -p "$work/oracle" "$work/empty"
docker run --rm --network none --cpus 4 --memory 8192m \
  -v "$PWD/solution:/solution:ro" -v "$work/oracle:/app/submission" \
  stride-dev bash /solution/solve.sh
for name in oracle empty custom tuned conventional
do
    docker run --rm --network none --cpus 2 --memory 4096m \
      -v "$work/$name:/app/submission:ro" stride-verify bash /tests/author_grader.sh
done
```

The [validation record](authoring/evidence/validation.json) includes local runtimes, per-fit medians and failure reports. [Calibration](authoring/evidence/calibration.json) contains the trial-by-fit matrices, bootstrap checks and development prediction hashes. The authoring directory stays outside both images.
