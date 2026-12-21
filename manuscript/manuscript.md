# Benchmarking tabular and traditional machine-learning models for recording-level paroxysmal atrial fibrillation classification from aggregated RR intervals

**Matheus Reis Ribeiro, Ewerson dos Santos Rodrigues, Victor Kingma**

> Working manuscript for the Data Science course. This document is an internal academic draft and is not currently intended for journal submission.

## Abstract

### Background

Paroxysmal atrial fibrillation may be missed by intermittent electrocardiographic examinations. Aggregated RR-interval statistics provide a compact representation for recording-level classification, but the relative performance of traditional classifiers and tabular foundation models remains uncertain.

### Methods

We analyzed 10,000 Holter-derived recordings containing 9,500 non-atrial-fibrillation records and 500 paroxysmal atrial-fibrillation records. Each recording was represented by ten RR-interval and signal-quality features. Six supervised baselines were evaluated: logistic regression, k-nearest neighbors, support vector classification, random forest, histogram-based gradient boosting, and multilayer perceptron. Hyperparameter selection used an inner three-fold stratified cross-validation within an outer five-fold stratified cross-validation. A stratified 20% holdout set was kept untouched until the final fit. The protocol was repeated with five fixed seeds. TabICLv2 was evaluated separately under the same recording-level data structure and repeated split design. Performance was assessed with balanced accuracy, precision, recall, F1-score, ROC-AUC, and average precision.

### Results

Among the six T15 baselines, SVC obtained the highest mean holdout ROC-AUC (0.9639), whereas HistGradientBoosting obtained the highest mean holdout average precision (0.7540). TabICLv2 achieved the highest mean cross-validation ROC-AUC (0.9714) and average precision (0.8232) among the models included in the T17 comparison. Its holdout ROC-AUC and average precision were 0.9782 and 0.8603, respectively. None of the 28 paired comparisons between TabICLv2 and the four common traditional baselines remained significant after Holm correction.

### Conclusions

The results support the use of recording-level RR summaries as a reproducible tabular benchmark. TabICLv2 showed the strongest descriptive ranking performance in the common-model comparison, but the small number of repeated inferential units prevents a definitive superiority claim. The study is an academic computational experiment and does not constitute clinical validation.

**Keywords:** atrial fibrillation; Holter monitoring; RR intervals; tabular learning; machine learning; imbalanced classification; screening.

## 1. Introduction

Atrial fibrillation is a common cardiac arrhythmia whose paroxysmal episodes may not be captured by intermittent examinations. Long-term Holter recordings provide a broader observation window, but their analysis can be computationally demanding when the full temporal signal is used. A compact representation based on RR-interval statistics offers a practical setting for comparing machine-learning methods at the recording level.

This study evaluates traditional classifiers and a tabular foundation model on a dataset of Holter-derived RR-interval summaries. The analysis treats each complete recording as one observation. This design avoids splitting intervals from the same recording across training and evaluation partitions, although it removes the temporal order of episodes.

The primary objective is to compare the ranking and threshold-dependent performance of traditional tabular models and TabICLv2 under a reproducible repeated evaluation protocol. The study also documents the effects of class imbalance, nested hyperparameter selection, model costs, and statistical uncertainty.

## 2. Materials and methods

### 2.1 Study design and data source

We conducted a retrospective computational classification experiment using the **10,000 RR Interval Data (9500 NAF & 500 PAF)** dataset. The dataset contains one aggregated record per Holter recording. It includes 10,000 complete records: 9,500 non-atrial-fibrillation records (NAF, class 0) and 500 paroxysmal atrial-fibrillation records (PAF, class 1). PAF therefore represented 5% of the records.

The dataset is publicly available through Figshare under DOI [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2). The repository stores the code, metadata, and derived results separately from the local data-processing workflow. The record identifier was excluded from model fitting.

### 2.2 Feature representation and preprocessing

Each recording was represented by ten features derived from the RR-interval sequence and signal-quality information: mean RR interval (`rr_mean_ms`), standard deviation (`rr_std_ms`), minimum RR interval (`rr_min_ms`), first quartile (`rr_q25_ms`), median (`rr_median_ms`), third quartile (`rr_q75_ms`), maximum RR interval (`rr_max_ms`), number of intervals (`n_intervals`), valid-interval fraction (`valid_fraction`), and noise fraction (`noise_fraction`). The binary target was `label`, with 0 denoting NAF and 1 denoting PAF.

Missing and non-finite values were removed before modeling. The feature matrix was then divided into a training portion and an evaluation portion by recording. No individual RR interval was treated as an independent observation. The unit of analysis was the complete Holter recording.

### 2.3 Traditional baseline models

The T15 baseline analysis evaluated six supervised classifiers:

1. logistic regression;
2. k-nearest neighbors (KNN);
3. support vector classification (SVC) with a radial basis function kernel;
4. random forest;
5. histogram-based gradient boosting (HistGradientBoosting);
6. multilayer perceptron (MLP).

Standard scaling was applied within pipelines for logistic regression, KNN, SVC, and MLP. Logistic regression used class-balanced weighting and L2 regularization. KNN used distance-based weighting. SVC used class-balanced weighting and probability estimates. Random Forest used class-balanced weighting and parallel tree fitting. HistGradientBoosting and MLP were included as additional non-linear baselines.

CatBoost, LightGBM, and XGBoost were checked as optional models. They were not installed in the execution environment and were not fitted.

### 2.4 Repeated nested evaluation of the T15 baselines

The T15 protocol used five fixed random seeds: 101, 202, 303, 404, and 505. For each seed, 20% of the records were reserved as a stratified holdout set. This holdout set was not used during model selection or outer cross-validation.

The remaining 80% of the data were evaluated using a stratified five-fold outer cross-validation. Within each outer-training fold, hyperparameters were selected using a separate three-fold stratified inner cross-validation implemented with `GridSearchCV`. The selection metric was average precision because the dataset contained a 95:5 class imbalance.

The inner search was refitted on each outer-training fold before predictions were generated for the outer-validation fold. The final model for each seed and algorithm was selected with the same three-fold inner search using the complete 80% training partition. It was then fitted on that partition and evaluated once on the untouched 20% holdout set.

The hyperparameter grids included the regularization parameter `C` for logistic regression and SVC, the number of neighbors for KNN, tree depth and feature subsampling for Random Forest, learning rate, number of boosting iterations, and leaf count for HistGradientBoosting, and hidden-layer architecture and L2 penalty for MLP.

### 2.5 TabICLv2 evaluation

TabICLv2 was evaluated in T16 as an open tabular foundation model using the same recording-level data representation. The experiment used the default `tabicl-classifier-v2-20260212.ckpt` checkpoint, `n_estimators=8`, `batch_size=4`, `random_state=0`, CPU execution, and no fine-tuning. The model used an in-context or zero-shot procedure in which the training portion of each split was supplied to the classifier and predictions were obtained for the corresponding evaluation portion.

The TabICLv2 protocol used a stratified 20% holdout for each of the five seeds and five-fold stratified cross-validation on the training portion. TabICLv2 was not included in the T15 nested hyperparameter search. Its results were therefore reported as a separate model-family evaluation and compared with the common traditional baselines in T17.

### 2.6 Performance measures

For each outer-validation fold and holdout evaluation, we calculated balanced accuracy, precision, recall, F1-score, ROC-AUC, and average precision. Balanced accuracy was included because of the unequal class frequencies. Precision, recall, and F1-score were calculated for the PAF class. ROC-AUC and average precision were calculated from the positive-class score or probability.

Results were summarized using the mean and standard deviation across the five seeds and, for the T15 outer evaluation, across the five outer folds. The complete fold-level results, selected hyperparameters, inner-search scores, holdout results, and execution metadata were retained in JSON and CSV artifacts.

### 2.7 Statistical comparison

The T17 statistical comparison used the five repetition-level means from each model. For cross-validation, the paired unit was the mean across the five folds within a repetition and seed. The formal comparison included TabICLv2 and the four traditional baselines available in the original common comparison: logistic regression, KNN, SVC, and Random Forest. The two additional T15 baselines, HistGradientBoosting and MLP, were reported descriptively because they were added after the original T17 comparison artifact was generated.

Two-sided paired Wilcoxon tests were performed for four baseline comparisons across seven metrics, resulting in 28 tests. Holm correction was applied jointly across the comparisons. The exploratory significance threshold was 0.05 after correction. The five paired repetitions were retained as the inferential units; individual folds were not treated as independent observations.

### 2.8 Computational cost and reproducibility

For T15, fitting time was recorded for each outer-fold search and final holdout fit. Total model time and an approximate change in process resident set size were also recorded. These measurements describe the execution environment and are not hardware-independent benchmarks.

The T15 baseline execution used Python 3.12 and scikit-learn 1.10.0 in the audited environment. TabICLv2 was executed separately with Python 3.12.3, TabICL 2.2.1, PyTorch 2.15.0, and CPU execution. The code, fixed seeds, structured outputs, and instructions for reproducing the analyses are available in the project repository.

## 3. Results

### 3.1 Dataset and evaluation structure

The analysis included 10,000 complete recording-level observations and ten input features. The class distribution was 9,500 NAF records and 500 PAF records. The same recording-level data representation was used for the T15 baselines and the TabICLv2 experiment.

The T15 baseline artifact contains 180 metric rows: 150 outer-validation observations from five seeds, six models, and five folds, plus 30 holdout observations from five seeds and six models. The holdout was preserved until final fitting for each model and seed.

### 3.2 T15 baseline performance

Table 1 reports the mean and standard deviation of the six T15 baselines across the five repeated seeds. The outer-validation values summarize the five-fold evaluation, while the holdout values summarize the final fit on the untouched 20% partition.

**Table 1. T15 baseline performance.** Values are mean ± standard deviation across repeated evaluations.

| Model | Evaluation | Balanced accuracy | Precision | Recall | F1-score | ROC-AUC | Average precision |
|---|---|---:|---:|---:|---:|---:|---:|
| Logistic Regression | Outer CV | 0.8922 ± 0.0159 | 0.3269 ± 0.0304 | 0.8800 ± 0.0317 | 0.4765 ± 0.0213 | 0.9538 ± 0.0132 | 0.6934 ± 0.0542 |
| Logistic Regression | Holdout | 0.8994 ± 0.0105 | 0.3232 ± 0.0218 | 0.8980 ± 0.0249 | 0.4751 ± 0.0110 | 0.9565 ± 0.0120 | 0.7106 ± 0.0266 |
| KNN | Outer CV | 0.6758 ± 0.0206 | 0.8879 ± 0.0378 | 0.3540 ± 0.0411 | 0.5049 ± 0.0449 | 0.8949 ± 0.0190 | 0.6398 ± 0.0467 |
| KNN | Holdout | 0.6966 ± 0.0155 | 0.8836 ± 0.0341 | 0.3960 ± 0.0321 | 0.5455 ± 0.0248 | 0.9173 ± 0.0132 | 0.6642 ± 0.0121 |
| SVC | Outer CV | 0.8845 ± 0.0172 | 0.3944 ± 0.0206 | 0.8370 ± 0.0338 | 0.5358 ± 0.0268 | 0.9525 ± 0.0124 | 0.6889 ± 0.0425 |
| SVC | Holdout | 0.8998 ± 0.0135 | 0.4082 ± 0.0357 | 0.8660 ± 0.0305 | 0.5544 ± 0.0153 | 0.9639 ± 0.0060 | 0.7396 ± 0.0255 |
| Random Forest | Outer CV | 0.7656 ± 0.0303 | 0.6936 ± 0.0700 | 0.5440 ± 0.0607 | 0.6083 ± 0.0504 | 0.9307 ± 0.0155 | 0.6570 ± 0.0467 |
| Random Forest | Holdout | 0.7746 ± 0.0163 | 0.7356 ± 0.0706 | 0.5600 ± 0.0339 | 0.6347 ± 0.0209 | 0.9547 ± 0.0034 | 0.6924 ± 0.0231 |
| HistGradientBoosting | Outer CV | 0.7576 ± 0.0301 | 0.8240 ± 0.0733 | 0.5210 ± 0.0599 | 0.6369 ± 0.0538 | 0.9421 ± 0.0149 | 0.7115 ± 0.0434 |
| HistGradientBoosting | Holdout | 0.7739 ± 0.0175 | 0.8257 ± 0.0520 | 0.5540 ± 0.0351 | 0.6624 ± 0.0303 | 0.9550 ± 0.0049 | 0.7540 ± 0.0197 |
| MLP | Outer CV | 0.7194 ± 0.0453 | 0.8324 ± 0.0841 | 0.4435 ± 0.0911 | 0.5742 ± 0.0817 | 0.9260 ± 0.0307 | 0.6705 ± 0.0756 |
| MLP | Holdout | 0.7489 ± 0.0489 | 0.8176 ± 0.0845 | 0.5040 ± 0.1001 | 0.6162 ± 0.0749 | 0.9481 ± 0.0190 | 0.7145 ± 0.0606 |

SVC obtained the highest mean holdout ROC-AUC among the six T15 baselines (0.9639). HistGradientBoosting obtained the highest mean holdout average precision (0.7540) and F1-score (0.6624). Logistic Regression achieved the highest holdout recall (0.8980) and balanced accuracy was similar to SVC, but its precision and F1-score were lower. These differences show that the choice of model depends on whether the study prioritizes ranking, recall, or threshold-dependent classification performance.

### 3.3 Comparison with TabICLv2

Table 2 compares TabICLv2 with the four traditional baselines included in the T17 common-model analysis. These baseline values are reported from the original common comparison artifact and may differ slightly from the expanded T15 rerun because the protocols and artifact versions were not identical.

**Table 2. Common-model comparison used in T17.** Values are mean ± standard deviation.

| Model | CV F1-score | CV ROC-AUC | CV average precision | Holdout F1-score | Holdout ROC-AUC | Holdout average precision |
|---|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.4753 ± 0.0074 | 0.9536 ± 0.0033 | 0.6956 ± 0.0115 | 0.4751 ± 0.0110 | 0.9565 ± 0.0120 | 0.7106 ± 0.0266 |
| KNN | 0.5415 ± 0.0048 | 0.8725 ± 0.0063 | 0.6211 ± 0.0161 | 0.5795 ± 0.0192 | 0.8892 ± 0.0073 | 0.6482 ± 0.0227 |
| SVC | 0.5358 ± 0.0161 | 0.9525 ± 0.0026 | 0.6933 ± 0.0144 | 0.5563 ± 0.0175 | 0.9660 ± 0.0045 | 0.7508 ± 0.0330 |
| Random Forest | 0.6086 ± 0.0110 | 0.9313 ± 0.0048 | 0.6612 ± 0.0136 | 0.6296 ± 0.0198 | 0.9544 ± 0.0038 | 0.6948 ± 0.0226 |
| **TabICLv2** | **0.7402 ± 0.0110** | **0.9714 ± 0.0015** | **0.8232 ± 0.0063** | **0.7806 ± 0.0281** | **0.9782 ± 0.0040** | **0.8603 ± 0.0153** |

TabICLv2 achieved the highest mean cross-validation ROC-AUC (0.9714) and average precision (0.8232) in the common-model comparison. The strongest traditional baseline reached 0.9536 for ROC-AUC and 0.6956 for average precision. The corresponding differences were 0.0178 and 0.1276. On the holdout evaluation, TabICLv2 reached a mean ROC-AUC of 0.9782 and average precision of 0.8603.

### 3.4 Paired statistical comparison

The T17 comparison included 28 paired tests: four traditional baselines, seven metrics, and one comparison for each baseline-metric pair. The paired unit was the repetition-level mean across the five outer folds. No comparison remained significant after Holm correction at the 0.05 threshold.

For ROC-AUC, the corrected p-value was 1 for the comparison with logistic regression, KNN, SVC, and Random Forest. The observed mean differences favored TabICLv2 by 0.0178, 0.0989, 0.0189, and 0.0401, respectively. For average precision, the observed differences were 0.1276, 0.2021, 0.1299, and 0.1620, respectively. These estimates describe the direction and magnitude of the observed differences, but the five paired repetition means provide limited inferential resolution after correction for 28 tests.

### 3.5 Computational cost and reproducibility

The T15 artifact recorded model fitting costs. The mean final holdout fitting times were approximately 0.41 seconds for Logistic Regression, 0.65 seconds for KNN, 37.74 seconds for SVC, 3.74 seconds for Random Forest, 2.81 seconds for HistGradientBoosting, and 6.89 seconds for MLP in the audited environment. These values are execution-specific and should not be interpreted as hardware-independent benchmarks.

TabICLv2 required approximately 1 hour and 55 minutes to complete its 30 CPU evaluations. It used no fine-tuning. All experiments retained fixed seeds and structured JSON or CSV outputs. The repository contains the executors, reports, dependencies, and instructions needed to reproduce the analyses without committing the local clinical data archive.

## 4. Discussion

The T15 baseline analysis showed different strengths across the six traditional models. SVC produced the strongest holdout ROC-AUC, while HistGradientBoosting produced the strongest holdout average precision and F1-score. Logistic Regression produced the highest recall and balanced accuracy among the baseline models. The results therefore depend on the selected operating objective, especially under the 95:5 class imbalance.

TabICLv2 ranked first for ROC-AUC and average precision in the common-model comparison. This descriptive pattern is consistent with the possibility that an in-context tabular model can perform well on a compact biomedical table. However, none of the paired comparisons remained significant after Holm correction. The result should be reported as a ranking pattern rather than as definitive evidence of superiority.

The recording-level representation reduces the risk of splitting intervals from the same Holter recording across partitions. It also removes temporal information about the onset and duration of arrhythmic episodes. The resulting models classify summaries of complete recordings and do not detect individual episodes in time.

The main limitations are the use of a single dataset, the absence of external validation, the strong class imbalance, the small number of repeated inferential units, and the lack of clinical validation. The TabICLv2 and T15 baseline protocols were run as separate analyses, and the formal T17 comparison covers only the four baseline models common to the original comparison artifact. External validation, calibration analysis, repeated interpretability analysis, and domain review remain future work.

## 5. Conclusions

This study provides a reproducible recording-level comparison of traditional classifiers and a tabular foundation model using aggregated RR-interval features. The six-model T15 baseline analysis identified SVC as the strongest baseline for holdout ROC-AUC and HistGradientBoosting as the strongest baseline for holdout average precision and F1-score. TabICLv2 achieved the highest descriptive ROC-AUC and average precision in the common-model comparison, but the paired statistical analysis did not yield a Holm-corrected significant comparison.

The findings support the use of this dataset and protocol as an academic benchmark for imbalanced tabular classification. They do not establish clinical utility or diagnostic performance.

## 6. Author contributions

- **Conceptualization:** Matheus Reis Ribeiro; Ewerson dos Santos Rodrigues
- **Data curation:** Matheus Reis Ribeiro
- **Formal analysis:** Victor Kingma
- **Methodology:** Matheus Reis Ribeiro
- **Software:** Ewerson dos Santos Rodrigues
- **Validation:** Ewerson dos Santos Rodrigues
- **Visualization:** Matheus Reis Ribeiro
- **Writing — original draft:** Victor Kingma
- **Writing — review and editing:** Victor Kingma
- **Project administration:** Ewerson dos Santos Rodrigues

Resources and Supervision were not assigned in the contribution statement provided by the team.

## 7. Code and data availability

The analysis code and structured results are available in the project repository:

<https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02>

The dataset is available from Figshare under DOI [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2). The raw archive is not reproduced in this manuscript file. The project documentation describes the local preparation and execution workflow.

## 8. Internal draft notes

- The introduction and discussion should receive a final team language review.
- Table 2 and the T17 inferential results use the original common-model artifact, which includes four traditional baselines. The expanded T15 models are reported descriptively in Table 1.
- The final manuscript should confirm whether the cost-sensitive threshold analysis and feature-importance analysis remain part of the course submission.
- The team should verify all references and decide whether a separate bibliography file is needed for the final delivery.
