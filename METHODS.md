# Technical protocol and model cards

## Progression score regression

**Purpose.** Investigate a simulated laboratory feed failure in offline research. Input is a baseline feature vector. Output is a one-year disease progression score. A point of absolute error has no established clinical significance here. The exercise cannot be used to make a diagnosis, choose treatment or determine trial eligibility.

**Data.** [scikit-learn diabetes](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_diabetes.html), 442 observations. Efron, Hastie, Johnstone and Tibshirani, Least Angle Regression (2004). Use raw values. Exclude the sex code from modelling, retain it for assessment. Age remains an input. Removing a field cannot remove all proxy information. The source documentation leaves some variable meanings uncertain, so the report uses numeric codes and original serum feature names.

**Training.** Random holdout seed 42, followed by seed 43 for calibration. Fit median imputation, standardisation and ridge regression (alpha 1) on 248 rows. Compare against the training median, which minimises training absolute loss among constant predictors. Reserve 83 for calibration and 111 for evaluation. No feature selection on test data.

**Uncertainty.** Use the 76th smallest absolute calibration residual for a symmetric 90% split conformal interval. This is the ceiling of 84 times 0.9. Marginal coverage assumes exchangeability. It need not hold per group or during a feed outage. A separate 5,000-resample percentile bootstrap estimates uncertainty in mean absolute error (MAE). Changes use paired test rows. Sex-code gaps resample within each group independently. Intervals condition on the fitted model. Repeated splits reuse records and are descriptive. No adjustment for multiple comparisons.

**Failure testing.** Hold all learned parameters and the interval radius fixed. Remove BMI, blood pressure or all six serum fields at test time, then impute with training medians. Simulate 10%, 25% and 50% serum outages using nested random sets and a deliberately age-concentrated ordering. The alternative pathway flags absent or infinite BMI and serum values and scores only retained rows. A lower MAE on a selected subset is not a causal improvement. The rule is specific to these inputs. It is not comprehensive schema or plausibility validation.

**Equity.** MAE and interval coverage by sex code, age band and their intersections, plus review rates by age and sex. Age 50 is illustrative. The MAE gap changes sign across splits. Small samples, no verified subgroup tolerances and missing demographic fields limit conclusions. Classification parity measures do not apply to a continuous target. No clinical decision was inferred by inventing a cutoff.

**Explanation.** For each standardised feature j compute coefficient times (input minus mean training input). These are the exact interventional Shapley contributions of a linear function using a training background. The intercept plus coefficient-weighted training mean is the expected output. Tests confirm reconstruction. This implementation uses the analytical formula, without the SHAP package. Correlation can make hypothetical feature combinations unrealistic. Attributions are model behaviour, not mechanisms of disease.

## Binary classification

**Purpose and data.** Compare errors on extracted sample features. [Wisconsin Diagnostic Breast Cancer](https://doi.org/10.24432/C5DW2B), Wolberg, Street and Mangasarian, UCI Machine Learning Repository, CC BY 4.0. Loaded through scikit-learn. Recode original class 0 to malignant positive. 569 samples, 30 measurements. No imaging pipeline or subgroup attributes. Age and sex from the unrelated diabetes data cannot be linked to this dataset.

**Training.** Stratified seed 42 split into 426 training and 143 held-out samples. Fit scaling on training data. Fixed logistic regression, 200-tree random forest, histogram gradient boosting and two-hidden-layer MLP (32 and 12 units, L-BFGS). No test-driven retraining. Optional models are outside the core evidence.

**Evaluation.** Report sensitivity, specificity, precision, accuracy, F1, false-negative rate and counts from 0.05 to 0.95 by 0.05. Positive means probability at or above threshold. ROC AUC measures ranking. Average precision summarises the precision-recall curve. Brier score is mean squared probability error. Calibration uses five equal-width bins, showing non-empty bins only. Counts matter because few samples fall in some bins. Add Gaussian noise with standard deviation 0.25 to each scaled test feature once, shared across models. No claim that this represents an actual device.

**Limitations.** A single small classification test set cannot establish a preferred algorithm. Threshold inspection is exploratory. Use a separate validation cohort for model and cutoff selection and new external data for final evaluation. Both datasets lack the provenance, deployment context, site variation and prospective validation needed for operational decisions.
