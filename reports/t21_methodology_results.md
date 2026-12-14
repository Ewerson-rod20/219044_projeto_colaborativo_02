# T21 — Methodology and results draft

This draft provides the technical sections of the paper in English. It is based on the reproducible artifacts published in the repository and is intended for internal review before incorporation into the final manuscript.

## 2. Methodology

### 2.1 Dataset and analytical unit

The study used the *10,000 RR Interval Data (9500 NAF & 500 PAF)* dataset, which contains Holter-derived RR-interval recordings. The dataset has 10,000 recordings: 9,500 non-atrial-fibrillation recordings (NAF, class 0) and 500 paroxysmal atrial fibrillation recordings (PAF, class 1). PAF therefore represents 5% of the observations [1].

The raw archive contains one CSV file per recording. Each file was read by the repository data-loading pipeline and converted into one analytical row. The ten predictors were `rr_mean_ms`, `rr_std_ms`, `rr_min_ms`, `rr_q25_ms`, `rr_median_ms`, `rr_q75_ms`, `rr_max_ms`, `n_intervals`, `valid_fraction`, and `noise_fraction`. These variables describe the level, dispersion, quantiles, extrema, number of valid intervals, and valid/noisy proportions of the RR series [2].

The Holter recording was the unit of independence. RR intervals from the same recording were never split across training and evaluation partitions. The audit found 10,000 valid analytical rows, no missing values, no duplicate rows, and no duplicate recording identifiers [2].

### 2.2 Experimental protocol

All models used the same external partitions. For each seed in `{101, 202, 303, 404, 505}`, 80% of the recordings were assigned to a stratified training set and 20% to an untouched stratified holdout set. Model selection and threshold selection used only the training portion. Within each training set, validation used `StratifiedKFold` with five folds, shuffling enabled, and the corresponding fixed seed.

The baseline models were Logistic Regression, K-nearest neighbors (KNN), support vector classification (SVC), and Random Forest. The tabular foundation model was TabICLv2. Logistic Regression used standardization, `class_weight="balanced"`, and `max_iter=2000`. Random Forest used 300 trees and `class_weight="balanced"`. The final SVC confirmation used an RBF kernel, `C=2.0`, probability estimates, and `class_weight="balanced"`. TabICLv2 was evaluated with `n_estimators=8`, `batch_size=4`, `random_state=0`, CPU execution, and no fine-tuning [3].

Preprocessing and model fitting were performed within each training split. The holdout was used only after the model and any decision threshold had been fixed. The TabICLv2 assessment followed the same external split structure and five-seed protocol as the baselines [3].

### 2.3 Evaluation metrics

Because PAF accounts for only 5% of the dataset, accuracy was not used as the primary criterion. The main metrics were ROC-AUC, average precision, F1, balanced accuracy, precision, and recall for PAF.

For binary predictions, precision, recall, and F1 were defined as

\[
\mathrm{Precision}=\frac{TP}{TP+FP},
\qquad
\mathrm{Recall}=\frac{TP}{TP+FN},
\]

\[
F1=2\times\frac{\mathrm{Precision}\times\mathrm{Recall}}
{\mathrm{Precision}+\mathrm{Recall}}.
\]

Balanced accuracy was the mean of sensitivity and specificity:

\[
\mathrm{Balanced\ Accuracy}=\frac{1}{2}
\left(\frac{TP}{TP+FN}+\frac{TN}{TN+FP}\right).
\]

ROC-AUC summarizes ranking performance across classification thresholds. Average precision summarizes the precision-recall curve and is particularly informative when the positive class is rare. Threshold-dependent metrics were reported at the default threshold of 0.50 for the initial model comparison. A separate threshold analysis was performed for the PAF-prioritized operating policy.

### 2.4 Statistical comparison

The inferential unit was the mean score across the five validation folds within each seed. Therefore, each model comparison had five paired observations per metric. TabICLv2 was compared with each of the four baselines using two-sided paired Wilcoxon tests. Holm correction was applied across 28 comparisons: four baseline models multiplied by seven recorded metrics. The adjusted significance level was 0.05 [4].

This design preserves the pairing created by the common splits and avoids treating the 25 validation folds as independent observations. The five-seed sample remains small, so the statistical tests were interpreted together with effect estimates and per-seed variation.

### 2.5 Interpretability and threshold analysis

Permutation importance was calculated on the holdout associated with seed 101 for Logistic Regression and Random Forest. Each feature was permuted five times, and importance was defined as the decrease in ROC-AUC relative to the unpermuted holdout. The analysis was descriptive and did not select a model or feature.

The final SVC threshold was selected independently for each seed using only out-of-fold training predictions. The operating objective was

\[
\mathrm{Cost}=5\times FN+FP,
\]

which corresponds to the internal policy `C_FN:C_FP=5:1`. After threshold selection, the model was refit on the complete training partition and evaluated on the untouched holdout. The fixed value 0.50 was retained as a descriptive comparator and was not used to select the cost-sensitive threshold [5].

## 3. Results

### 3.1 Cross-validation and holdout performance

TabICLv2 produced the highest mean ROC-AUC and average precision in both cross-validation and holdout evaluation. Its mean cross-validation ROC-AUC was 0.9714, compared with 0.9536 for the best baseline. Its mean cross-validation average precision was 0.8232, compared with 0.6956 for the best baseline. The corresponding holdout values were 0.9782 and 0.8603 for TabICLv2.

| Model | CV F1 | CV ROC-AUC | CV average precision | Holdout F1 | Holdout ROC-AUC | Holdout average precision |
|---|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.4753 ± 0.0074 | 0.9536 ± 0.0033 | 0.6956 ± 0.0115 | 0.4751 ± 0.0110 | 0.9565 ± 0.0120 | 0.7106 ± 0.0266 |
| KNN | 0.5415 ± 0.0048 | 0.8725 ± 0.0063 | 0.6211 ± 0.0161 | 0.5795 ± 0.0192 | 0.8892 ± 0.0073 | 0.6482 ± 0.0227 |
| SVC | 0.5358 ± 0.0161 | 0.9525 ± 0.0026 | 0.6933 ± 0.0144 | 0.5563 ± 0.0175 | 0.9660 ± 0.0045 | 0.7508 ± 0.0330 |
| Random Forest | 0.6086 ± 0.0110 | 0.9313 ± 0.0048 | 0.6612 ± 0.0136 | 0.6296 ± 0.0198 | 0.9544 ± 0.0038 | 0.6948 ± 0.0226 |
| **TabICLv2** | **0.7402 ± 0.0110** | **0.9714 ± 0.0015** | **0.8232 ± 0.0063** | **0.7806 ± 0.0281** | **0.9782 ± 0.0040** | **0.8603 ± 0.0153** |

The complete comparison is available in the [T16 report](t16_tabicl.md), and the structured results are stored in `results/tabicl_results.json`. The comparative figure is `results/t17_cv_comparison.png`.

![Cross-validation comparison](../results/t17_cv_comparison.png)

The F1 scores were lower than the ranking metrics for several baselines because the default 0.50 threshold did not optimize the minority-class operating point. TabICLv2 had the highest default-threshold F1, but threshold-dependent metrics were not used alone to select the final operating model.

### 3.2 Paired statistical comparison

TabICLv2 had a positive mean difference over Logistic Regression in ROC-AUC of 0.0178 and in average precision of 0.1276. The corresponding differences over SVC were 0.0189 and 0.1299. The differences were positive in all five paired repetitions for these two ranking metrics.

None of the 28 paired comparisons remained significant after Holm correction. The result reflects the five paired repetitions and the resulting low power of the exact tests after multiplicity correction. The effect estimates and repeated holdout values are therefore reported alongside the adjusted p-values rather than replaced by a binary significance statement [4].

### 3.3 Feature sensitivity

The permutation analysis showed that the models relied mainly on statistics describing RR level, dispersion, and extreme values. For Logistic Regression, `rr_mean_ms` and `rr_std_ms` ranked first and second, with mean ROC-AUC decreases of 0.4455 and 0.3090. For Random Forest, `rr_max_ms` and `rr_std_ms` ranked first and second, with mean decreases of 0.0992 and 0.0957.

`noise_fraction` ranked ninth among the ten features for both models. Its mean ROC-AUC decrease was 0.0025 for Logistic Regression and 0.0073 for Random Forest. `n_intervals` ranked tenth for Logistic Regression and fourth for Random Forest. These values describe the seed-101 holdout and do not establish causal or clinical importance [6].

| Feature | Logistic Regression importance | Rank | Random Forest importance | Rank |
|---|---:|---:|---:|---:|
| `rr_mean_ms` | 0.4455 ± 0.0247 | 1 | 0.0530 ± 0.0036 | 3 |
| `rr_std_ms` | 0.3090 ± 0.0207 | 2 | 0.0957 ± 0.0104 | 2 |
| `rr_median_ms` | 0.1521 ± 0.0062 | 3 | 0.0145 ± 0.0058 | 7 |
| `rr_q25_ms` | 0.1468 ± 0.0077 | 4 | 0.0310 ± 0.0040 | 5 |
| `rr_q75_ms` | 0.1226 ± 0.0097 | 5 | 0.0297 ± 0.0040 | 6 |
| `rr_max_ms` | 0.0529 ± 0.0026 | 6 | 0.0992 ± 0.0118 | 1 |
| `rr_min_ms` | 0.0053 ± 0.0047 | 7 | 0.0131 ± 0.0064 | 8 |
| `valid_fraction` | 0.0025 ± 0.0023 | 8 | 0.0064 ± 0.0029 | 10 |
| `noise_fraction` | 0.0025 ± 0.0023 | 9 | 0.0073 ± 0.0023 | 9 |
| `n_intervals` | 0.0007 ± 0.0005 | 10 | 0.0357 ± 0.0073 | 4 |

![Permutation importance](../results/t18_permutation_importance.png)

### 3.4 Cost-sensitive SVC operating point

The final SVC analysis prioritized PAF recall by assigning five times more cost to a false negative than to a false positive. The threshold was selected from out-of-fold training predictions for each seed. The mean selected threshold was 0.174 ± 0.015.

At this operating policy, mean PAF recall was 0.796, mean F1 was 0.666, and mean balanced accuracy was 0.882. The mean cost was 161.4. At the fixed threshold of 0.50, mean PAF recall was 0.604 and mean cost was 212.6. The cost-sensitive rule therefore reduced the observed mean cost by approximately 24% while increasing the number of false positives.

The sum of the five holdout confusion matrices was TN=9,203, FP=297, FN=102, and TP=398. The threshold policy was applied separately within each training split; the mean value 0.174 is a summary and is not a universal threshold for future samples [5].

| Operating policy | Mean threshold | Balanced accuracy | F1 | Precision | PAF recall | Mean cost `5×FN+FP` |
|---|---:|---:|---:|---:|---:|---:|
| SVC, cost-sensitive threshold | 0.174 ± 0.015 | 0.882 | 0.666 | 0.574 | 0.796 | 161.4 |
| SVC, fixed threshold | 0.500 | 0.798 | 0.690 | 0.808 | 0.604 | 212.6 |

![SVC cost comparison](../results/t20_svc_confirmation_cost.png)

## References

[1]: https://doi.org/10.6084/m9.figshare.28000112.v2 "Figshare — 10,000 RR Interval Data (9500 NAF & 500 PAF)"
[2]: dataset_audit.md "Dataset audit — Group 02"
[3]: t16_tabicl.md "T16 — Evaluation of a tabular foundation model"
[4]: t17_comparative_analysis.md "T17 — Statistical comparison and computational cost"
[5]: t20_svc_confirmation.md "T20 — Final SVC confirmation with 5:1 cost"
[6]: t18_interpretability.md "T18 — Feature interpretability and sensitivity"
