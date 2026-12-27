# Provenance and rights

Monica A. Daley, Anne Koelewijn and Maria Eleni Athanasiadou, 16 July 2025. [Data from the muscle force study, v2](https://doi.org/10.5281/zenodo.15968637). The [Zenodo record](https://zenodo.org/records/15968637) covers both archives under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The file `deposit.json` preserves selected record metadata, the stated licence and the repository file checksums. Redistribution and adaptation require attribution and an indication of changes. No endorsement is implied.

This bundle contains filtered and reformatted experimental data and extracted numerical weights. The source code here implements the computations independently. The method reference is [Athanasiadou et al. (2025)](https://doi.org/10.1242/jeb.250268), Figure 2A, Table 1 and Figure 4A. The [code archive](https://doi.org/10.5281/zenodo.15836088) and [corresponding tag](https://github.com/adkoele/NNvsHillModel/tree/Files4Submission2JExpBiol) define the following transformations.

1. In `GuineaFowlDataNNModelTraining.zip` select `Guinnea Fowls Share/Bl3/`, the first muscle column, in numeric trial order. Select all 13 trials. LG is the lateral head of the gastrocnemius. The source trial r01 is level running at 1.8 m/s. Split after 178630 of 223288 samples. Each private file numbered i is the whole trial r(i+1), covering r02 through r13 in order.
2. Follow `loadDataFile.m`, `filtEMG.m` and `generateAvgMaxEMGForEachBird.m`. Filter at the measured sampling rate with third-order Butterworth sections and forward-backward filtering, using nine reflected samples. Delay the normalized envelope by the integer part of 23.6 ms divided by the sample period. Normalize using the average of within-trial means of peaks above 0.1 across r03, r06, r07 and r12. This fixed, input-only statistic from the study is part of preprocessing. It uses no buckle readings. No other raw trials enter the public image.
3. Use column H of the morphology workbook for BL3, exactly as `getMuscleParameters.m` does. Its heading is G. The adjacent LG-only area would change the published normalization. The stress is 0.2879 N per square millimetre. Retain binary64 measurements and do not decimate any evaluation case.
4. In `NetworksAndParameterFiles.zip` extract `network_r01_15_05_2025.mat` and `optresult_05062025_Bl3d2_r01_baselineHillModel.mat`. Only these two members are needed. They were read using ZIP ranges and verified with the archive CRCs and recorded SHA-256 digests. The full network archive was not downloaded. The data archive was verified in full against the deposit checksum.
5. Read the ten fitted entries in `res`, in order. The separate best model is a duplicate of variant seven. Use each model's input transform, affine maps, activation and linear readout. The source and evaluation routines are `NN_training_singletrial.m`, `Analysis/Analysis_singletrialNNvsHill.m`, `Analysis/getForce.m` and `Analysis/rsquare.m`. The MATLAB fit-object cell offsets in the conversion are release specific. The converter verifies both member hashes before interpreting them.

To reproduce from locally downloaded original archives use the pinned numerical packages in the image plus `xlrd==2.0.2` in a separate authoring environment. From the task root run the following with an unused destination.

```bash
python authoring/provenance/rebuild.py GuineaFowlDataNNModelTraining.zip NetworksAndParameterFiles.zip reconstructed
```

The rebuild has been compared byte for byte with the packaged data, fitted neural networks and Hill parameters. No network request is made by the converter or either container.
