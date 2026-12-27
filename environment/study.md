# What the three signals measure

A tendon buckle measured tensile force in a guinea fowl running on a treadmill. Sonomicrometry measured the length of contracting muscle fascicles. An electromyogram recorded electrical activity. During an obstacle trial the foot sometimes lands on a raised surface, changing the load on a muscle that may already be active. Foot contact and motor-unit recruitment are unobserved.

| Column | Variable | Interpretation |
| --- | --- | --- |
| 0 | Fascicle length | Length in units of the study's reference fibre length. A value of one denotes that reference length. |
| 1 | Fascicle velocity | Reference lengths per second. Negative values indicate shortening. The recorded derivative was low-pass filtered at 6 Hz. |
| 2 | Activation | A rectified and smoothed EMG envelope, normalized to the bird's high-speed trials and delayed by 23.6 ms with whole-sample truncation. This proxy can exceed one. |

The target is measured tendon force divided by the estimated maximum isometric force. Use that dimensionless quantity directly. The original preprocessing fixes the scale for all trials in this bird. The 30 Hz high-pass filter, rectification and 6 Hz low-pass filter have already been applied to the EMG. The simultaneous velocity is a smoothed signal. Differencing the public length series would give a different signal.

The baseline comparison in the study used a Hill-type model. The normalized contractile force multiplies activation, a bell-shaped dependence on length and a velocity response with separate shortening and lengthening branches. A passive element contributes tension above slack length. In a dynamic stride, activation at a given length may coincide with very different force depending on the load borne by the tendon. Activation and length alone do not identify the instantaneous force.

The published NN-r01 comparison used feedforward regression with architecture and activation chosen by Bayesian optimization. The investigators repeated the search ten times. They standardized length, velocity and the response using the fitting portion and restored force units before comparing predictions with the buckle measurements.

## Study and rights

Maria Eleni Athanasiadou, Monica A. Daley and Anne D. Koelewijn (2025), [Neural networks estimate muscle force in dynamic conditions better than Hill-type muscle models](https://doi.org/10.1242/jeb.250268), Journal of Experimental Biology 228, jeb250268. The relevant experiment is Figure 2A and the Bird 1 LG row of Table 1 for NN-r01.

Monica A. Daley, Anne Koelewijn and Maria Eleni Athanasiadou (2025), [data and fitted models, version 2](https://doi.org/10.5281/zenodo.15968637), Zenodo. The deposit is distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This extract selects the lateral gastrocnemius, filters and normalizes channels according to the study, divides trial 1 in time and converts MATLAB records to NumPy arrays. No endorsement by the authors is implied.

The [analysis code release](https://doi.org/10.5281/zenodo.15836088) documents the preprocessing and metric. The offline notes here summarize the relevant methods.
