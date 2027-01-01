# Analysis decisions before reading the Event 2 key

The previous experiment is excluded. Its outcomes played no part in fitting this study. The selection criterion here is the highest-scoring original Event 2 entry whose time-limited, pre-release forecast is backed by a paper and released method. Use all 40 original Set B patients, no Set A data, ordinary correct count times 2.5, match at 37, tolerance zero. Keep this fixed whatever the results.

Public knowledge includes the published score, the organizers' class totals, the methods, the authors' Table 1 predictions and the original software. Table 1 is a cross-check of the prediction vector, never the target labels. Do not supply Table 1, fitted networks, original test identifiers or case-specific classifications to the solver. Calibration and input fidelity checks can see unlabeled histories. The key is a separate file and is unnecessary for generating any predictions. This local check is not an independent blind human or agent trial.

## Primary model

Refit the published four-block method separately for each eligible historical record using only the training traces in the development image. Use the software conventions documented in the offline study notes where they differ from the text. Compare selected windows and fitted arrays to the archived training models. This comparison is for implementation fidelity. Fitted arrays do not enter either training program. Check all 40 transformed input histories against the release without using forecast outcomes.

## Prespecified custom model

Test whether learning a single joint future from matched patients removes the need for a cascade. The first model already observes the recent physiological state. The remaining network inputs are deterministic transformations of it. A direct multi-output kernel can represent a correlated hour without passing predictions forward. Keep the published physical scaling, shape matching, time grid, continuity criterion for fitting, and onset proxy. Refit each span and lag with the direct estimator. Use the published initial spread. Use no previously fitted or selected parameters. The standalone program in direct.py imports no reference modules. It reads only the solver's training files during fit and an anonymous pressure history at prediction. This is a related scientific alternative, not an independent research group.

## Comparisons

Report all methods in experiments.py. Use one excluded patient per development fold, including exclusion of their entire smoothed template. The code fits patient-specific donor models independently, so excluding one whole fitted model is equivalent to leaving its patient out of training. Fit the median cutoff, logistic regression, RBF classifier and tree ensemble inside each fold. Include a constant, last pressure, recent levels, linear extrapolation, nearest trajectory transfer and a literal half-hour alarm on the reference forecast. Do not use the development ranking to overrule the published choice or the designated custom method.

Freeze the code and comparison design. Generate and hash every method's predictions before obtaining the official answer file. Compare the reference classifications with the published table and score all methods once against the official labels. Report discrepancies and failures, with no parameter search on the test results. Repeat deterministic refits in ten seeded traversal orders for stability. Compare methods on paired patients, using 10,000 shared bootstrap samples and seed 2009. These intervals describe this small panel, not an additional margin or a significance condition. The hashes document local file identity. They are not third-party timestamps.
