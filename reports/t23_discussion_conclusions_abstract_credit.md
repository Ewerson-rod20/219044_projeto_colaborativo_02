# T23 — Discussion, conclusions, abstract, and CRediT draft

This document completes the draft of the manuscript's discussion, conclusions, abstract, keywords, and contribution statement. The author list and order are confirmed as Matheus Reis Ribeiro, Ewerson dos Santos Rodrigues, and Victor Kingma; the individual CRediT roles remain pending team confirmation.

## Provisional title

**Benchmarking tabular foundation and traditional models for recording-level paroxysmal atrial fibrillation classification from aggregated RR intervals**

## Abstract

**Background:** Paroxysmal atrial fibrillation can be missed by intermittent electrocardiographic examinations. Aggregated RR-interval statistics provide a compact representation for recording-level screening, but the relative value of tabular foundation models and traditional classifiers remains uncertain.

**Methods:** We analyzed 10,000 Holter-derived recordings containing 9,500 non-atrial-fibrillation and 500 paroxysmal atrial fibrillation recordings. Each recording was converted into one row with ten RR and signal-quality features. Logistic Regression, K-nearest neighbors, support vector classification, Random Forest, and TabICLv2 were evaluated with a stratified 20% holdout, five-fold stratified cross-validation, and five fixed seeds. Ranking metrics, paired Wilcoxon tests with Holm correction, permutation importance, and a cost-sensitive SVC threshold were used.

**Results:** TabICLv2 obtained the highest mean cross-validation ROC-AUC (0.9714) and average precision (0.8232). Its holdout ROC-AUC and average precision were 0.9782 and 0.8603. None of the 28 paired comparisons remained significant after Holm correction. RR level, dispersion, and extreme-value features had the largest permutation importance, while `noise_fraction` ranked ninth of ten features in both evaluated models. A threshold selected with `C_FN:C_FP=5:1` increased mean SVC PAF recall from 0.604 to 0.796 and reduced mean observed cost from 212.6 to 161.4.

**Conclusions:** TabICLv2 showed the strongest descriptive ranking performance on this compact RR table. The small number of inferential repetitions prevents a definitive superiority claim. Cost-sensitive thresholding improved the selected screening objective at the expense of precision.

## Keywords

Atrial fibrillation; Holter monitoring; RR interval; tabular learning; foundation model; machine learning; screening

## Highlights

- TabICLv2 ranked first on ROC-AUC and average precision.
- RR level and dispersion carried most permutation importance.
- Noise fraction ranked ninth among ten features.
- Cost-sensitive thresholding increased PAF recall.
- The complete pipeline preserves recording-level independence.

## 4. Discussion

### 4.1 Main findings

The comparison supports a descriptive advantage for TabICLv2 on the aggregated RR representation. TabICLv2 achieved the highest mean ROC-AUC and average precision in both cross-validation and holdout evaluation. The cross-validation differences against the strongest baseline were 0.0178 for ROC-AUC and 0.1276 for average precision. This pattern is consistent with the hypothesis that an in-context tabular model can perform well on a compact biomedical table.

The inferential result is more limited. None of the 28 paired comparisons remained significant after Holm correction. The comparison used five paired repetition means, so the exact tests had low power after multiplicity correction. The result supports reporting the effect estimates and their direction, but it does not establish that TabICLv2 is superior to every traditional model in this dataset.

The ranking and threshold-dependent metrics provide different information. The models produced stronger ROC-AUC and average precision than default-threshold F1 values might suggest. The default threshold of 0.50 was not designed to prioritize the minority PAF class. This separation supports evaluating model ranking before choosing an operating point.

### 4.2 Relation to RR-based AF detection

The feature sensitivity results are compatible with the physiological motivation for RR-based classification. Measures of RR level, dispersion, and extrema accounted for the largest observed permutation effects. Logistic Regression relied most on `rr_mean_ms` and `rr_std_ms`, whereas Random Forest relied most on `rr_max_ms` and `rr_std_ms`. The models therefore used information related to the distribution and irregularity of beat-to-beat intervals.

`noise_fraction` ranked ninth in both models. In the evaluated holdout, its marginal contribution was small relative to the RR statistics. This finding does not imply that signal quality is irrelevant. Noise can affect the reliability of the derived statistics, and correlated features can hide information from a single-feature permutation. The result supports retaining quality variables for sensitivity analysis rather than assuming that they are primary discriminators.

The use of one row per Holter recording distinguishes this analysis from studies that classify short RR segments. The aggregation simplifies the table and reduces the risk of splitting one recording across partitions. It also removes the temporal order of episodes. The method is therefore a recording-level prediction experiment rather than a temporal episode detector.

### 4.3 Cost-sensitive screening analysis

The SVC threshold analysis illustrates why a model cannot be selected from ranking metrics alone. Selecting the threshold with `C_FN:C_FP=5:1` increased mean PAF recall from 0.604 to 0.796. The mean observed cost decreased from 212.6 to 161.4, which corresponds to an approximate 24% reduction under the predefined cost function.

The recall increase required more positive predictions. Precision decreased from 0.808 to 0.574, and the aggregate holdouts contained 297 false positives and 102 false negatives. This trade-off matches a screening-oriented policy that assigns greater weight to missed PAF cases. The ratio remains an internal analysis choice and requires clinical or domain review before any operational use.

### 4.4 Reproducibility and interpretability

The study uses a public dataset, a repository-based data reader, fixed seeds, common partitions, and published structured results. The inferential unit is the repeated recording-level evaluation rather than an individual RR interval. These choices make the comparison auditable and prevent an inflated sample size caused by treating within-recording intervals as independent.

The interpretability analysis uses permutation importance for Logistic Regression and Random Forest on one holdout. It provides a model-specific description of predictive sensitivity. It does not estimate causal effects, and it does not evaluate the TabICLv2 feature use. A future analysis should repeat the sensitivity calculation across seeds and add a computationally feasible explanation method for the foundation model.

### 4.5 Limitations and next steps

The study has five main limitations. First, it uses one dataset from one source and has no external validation cohort. Second, the class distribution is strongly imbalanced, with PAF representing 5% of the recordings. Third, only five repeated inferential units were available for paired testing. Fourth, permutation importance was evaluated on one seed and two baseline models. Fifth, baseline execution times were not recorded in the original comparative artifact, so the study does not support a complete efficiency comparison.

The aggregated representation also removes temporal sequence information. A model can classify the recording-level summary without identifying when an episode occurred. The results should therefore be interpreted as predictive evidence for this table and protocol, not as clinical validation or a diagnostic system.

The next steps are external validation, repeated interpretability analysis, subgroup and temporal sensitivity analyses, calibration assessment, and review of the cost ratio by a domain specialist. The manuscript also requires internal author review and confirmation of the contribution statement before submission.

## 5. Conclusions

TabICLv2 produced the strongest descriptive ranking performance for PAF classification from the aggregated RR table. It reached mean cross-validation ROC-AUC of 0.9714 and average precision of 0.8232, while no comparison survived Holm correction across the 28 paired tests.

The models relied primarily on RR level, dispersion, and extreme-value features. `noise_fraction` had low marginal permutation importance in the evaluated holdout. The cost-sensitive SVC threshold increased PAF recall and reduced the observed cost under the predefined 5:1 policy, with lower precision as the trade-off.

The contribution of this study is a recording-level, reproducible comparison that separates ranking performance, feature sensitivity, and threshold selection. External validation and domain review are required before the findings can support clinical or operational decisions.

## 6. Provisional CRediT statement

The final CRediT statement cannot be completed until the team confirms each member's individual contribution. The following role allocation is a working draft based on the task plan:

- **Conceptualization:** [Team member to confirm]; [Team member to confirm]
- **Data curation:** [Team member to confirm]
- **Formal analysis:** [Team member to confirm]
- **Methodology:** [Team member to confirm]
- **Software:** [Team member to confirm]
- **Validation:** [Team member to confirm]
- **Visualization:** [Team member to confirm]
- **Writing — original draft:** [Team member to confirm]
- **Writing — review and editing:** All confirmed authors
- **Project administration:** [Team leader to confirm]
- **Supervision:** [Instructor or supervisor to confirm, if applicable]

Before submission, the team must replace the contribution placeholders, verify that every listed author satisfies the authorship criteria, and approve the final manuscript. The CRediT taxonomy should describe actual contributions rather than planned or assumed roles.

## T23 status

The writing stage of T23 is **complete**. The author list and order are confirmed; individual contributions and final CRediT wording remain an administrative finalization step for the submission package.
