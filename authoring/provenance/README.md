# Record provenance and reconstruction

The package contains information from George B. Moody and Li-wei Lehman, [PhysioNet Challenge 2009, version 1.0.0](https://physionet.org/content/challenge-2009/1.0.0/), based on MIMIC II. This modified database is offered under the [Open Data Commons Attribution License v1.0](https://physionet.org/content/challenge-2009/view-license/1.0.0/). Section 3.1 covers extraction, derivative databases, copies and distribution. Attribution and the link to the terms are included here and in the development image. No outside clinical database or patient chart is redistributed.

## Sources

- [Moody and Lehman, Computers in Cardiology 2009, 541–544](https://physionet.org/files/challenge-2009/1.0.0/papers/0541.pdf), sections 2 and 3. The authors selected training cases from the earlier collection and test cases from new, previously unposted records. Test B contains 40 patients. Test A contributes nothing.
- [Henriques and Rocha, Computers in Cardiology 2009, 549–552](https://physionet.org/files/challenge-2009/1.0.0/papers/0549.pdf), equations 6–8, sections 3.1–3.2, Table 1. Table 1 contains the authors' predictions. It is not the outcome file.
- [Original software and numerical archive](https://physionet.org/files/challenge-2009/1.0.0/sources/Henriques/). Use this directory as the root for the paths in `sources.sha256`. The source of the pressure transformations and reference conventions is the 2009 software by Jorge Henriques and Teresa Rocha, copyright 2009, distributed under the GNU General Public License. The new Python implementations of the method are provided as source under GPL version 3 or later. See `GPL-3.0.txt`. No MATLAB runtime, original scripts, binary network files, original MATLAB forecast files or article PDF are bundled. The public notes summarize the methods and software in new wording. The challenge site credits the articles under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- [Official classifications](https://physionet.org/files/challenge-2009/1.0.0/event-2-answers.txt) and [final standings](https://physionet.org/content/challenge-2009/1.0.0/final-scores). These were released separately. The input conversion never reads either file.

## Input conversion

Run `python authoring/provenance/prepare.py HENRIQUES_DIR NEW_DIRECTORY` from the bundle root with the pinned scientific packages. Use a fresh output directory. It writes the historical and test inputs, training groups and a manifest of original data and software files. The conversion uses no network. Compare the output manifest with the included one. For a local copy of the archive, run `sha256sum -c /absolute/path/to/sources.sha256` inside its Henriques directory. Full-precision text is used for signal transport. No numeric pressure prediction or subdecimal pressure matching is required from participants.

The source MIMIC_TRAIN_TXT directory lists the original training data. Read the file order and channel exceptions from mainPreProcessingABPSignal.m. Each file has time and date fields followed by numerics. For a one-based alignment index t in the corresponding Indice file, development inputs use samples t−600 through t−1. This leaves even the alignment sample out. Names H1, H2, C1 and C2 identify original training strata. No development label is computed from smoothed data. The supplementary training templates are column 2 of the released dataTrain/BP files, using samples t−599 through t+60 and filtered on the longer record. They are training material only. The published entry excluded a40234, which the software and data identify as C2_4 even though the paper calls it C1 number 4. It remains available for development. Each development patient is removed from the donor pool during their trial.

Each MIMIC_TEST_MAT file from 201bnm.mat through 240bnm.mat contains 36,000 one-second values. Apply the per-record gain and baseline in mmBaseGain.m before averaging each consecutive block of 60 samples. No post-cutoff value is needed. Only the 600 minute means reach the predictor. The source dataTest tables contain 60 trailing copies of the final observed value, verified constant and excluded. The solver has no access to these tables or the original filenames.

## Fidelity

Run `python authoring/provenance/compare.py HENRIQUES_DIR` against the included bundle. It compares the training-only reconstruction to DATHC_B, DATSET_B, DATOS_B and all 236 corresponding NET files in NNmodels. It checks the calibrated histories against the first 600 filtered values per case in dataTest. See `authoring/evidence/reconstruction.log` for the result and combined weight-file digest. No Results directory is needed. The reference pipeline fits its own coefficients using the training data in the solver image.

The numeric comparisons in these checks are for reconstruction fidelity only. The sole performance measure is the fraction of correct patient labels.

## Training and label checks

Run `python authoring/provenance/training_check.py HENRIQUES_DIR` to verify the channel and alignment by rebuilding all 60 smoothed training templates from the full source histories. Some readings outside the development inputs have characters appended to a negative missing-data marker. The check treats any field beginning with the original −99.99 sentinel as missing. The exported 600-minute inputs require no such repair. All 60 histories and all 60 templates were checked. The original labels follow their study groups directly.

Verify the separate event file against `outcome.sha256`. Run `python authoring/provenance/outcomes.py PATH_TO_EVENT_FILE NEW_TRUTH_CSV` to recreate the verifier key. This checks that the organizer file covers exactly the 40 original records and contains one H or C for each. No forecast enters this operation. The converter adds a CSV header and converts the separator. The official file was obtained only after the local forecasts were fixed.
