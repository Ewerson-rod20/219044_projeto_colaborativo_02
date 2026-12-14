# T22 — Introduction, literature review, and research questions

This draft supplies the introduction and research framing for the manuscript. It is aligned with the dataset, protocol, and results documented in the repository.

## 1. Introduction

Atrial fibrillation (AF) is an irregular cardiac rhythm associated with clinically relevant complications, including thromboembolic events and heart failure. Paroxysmal atrial fibrillation (PAF) is particularly difficult to identify because episodes can be intermittent and asymptomatic. Short or intermittent electrocardiographic examinations can therefore miss an episode that is not present during acquisition. Long-term Holter monitoring increases the observation window, but reviewing 24-hour recordings manually requires substantial clinical time [1] [2].

The ventricular response during AF produces irregular R-R intervals. This property makes RR-derived representations attractive for automated screening. Previous studies have used RR interval statistics, histograms, transition patterns, and temporal models to distinguish AF from normal rhythm or other rhythm classes [2] [3]. RR-based methods reduce the representation to information that can be extracted from long recordings and processed without presenting the complete waveform to a classifier.

The choice of representation creates a practical trade-off. A compact table of per-recording statistics is easier to audit, reproduce, and deploy than a high-dimensional sequence model. It also removes the temporal order of individual beats. The model must therefore be evaluated with a protocol that keeps the recording as the independent unit and separates model ranking from the operating threshold used for PAF screening.

This study evaluates that setting with the *10,000 RR Interval Data (9500 NAF & 500 PAF)* dataset. The dataset contains 9,500 non-atrial-fibrillation recordings and 500 PAF recordings derived from 24-hour Holter monitoring [4]. Each recording is converted into one analytical row with ten RR and signal-quality features. The resulting class distribution is 95% NAF and 5% PAF.

The study compares traditional tabular models with TabICLv2, a tabular foundation model based on in-context learning. The comparison uses common stratified partitions, five repeated seeds, ranking metrics suited to class imbalance, paired statistical tests, permutation-based feature sensitivity, and a cost-sensitive threshold analysis. The goal is to determine whether a tabular foundation model provides a consistent advantage over optimized traditional baselines for this compact RR representation.

## 2. Literature review

### 2.1 RR intervals as a representation for atrial fibrillation detection

Clinical AF detection is based on ECG evidence, including rhythm irregularity and the absence of a normal P wave. The R-R interval captures ventricular beat-to-beat timing and can preserve useful information about the irregular rhythm even when the complete ECG waveform is not used [2]. Duan et al. represented R-R interval segments with probability-density information and classified them with a support vector machine. Their study used records from the MIT-BIH atrial fibrillation, long-term atrial fibrillation, and normal sinus rhythm databases [2].

Rao and Martis extracted time-domain features from RR series and compared traditional and ensemble classifiers on the PhysioNet Challenge 2017 dataset. Their feature set included measures such as the RR mean, dispersion, successive differences, and histogram-derived descriptors [3]. The study illustrates the value of engineered RR features, but it also shows why results from separate studies are difficult to compare. The databases, class definitions, segment construction, preprocessing, and validation procedures differ across experiments.

A 2024 systematic review of machine-learning methods for AF detection reports the same methodological diversity. Studies use public ECG databases, institutional ECG recordings, and wearable signals. Their performance changes with the data source, preprocessing, feature extraction, and validation design [1]. The review also identifies interpretability, noise, portability, and computational requirements as relevant barriers to clinical use. These issues are directly relevant to a per-recording Holter table that includes both physiological statistics and quality-related variables.

The present study follows the RR-based representation literature but changes the analytical unit. Instead of treating short RR segments as independent examples, it aggregates each Holter recording into one row. This choice prevents intervals from one recording from appearing in both training and evaluation partitions. It also makes the target a recording-level classification problem, which matches the structure of the released dataset.

### 2.2 Class imbalance, validation, and the screening objective

The positive class in this study represents only 5% of the records. A classifier that predicts the majority class for every observation would obtain high accuracy while failing to identify PAF. Ranking metrics such as ROC-AUC and average precision, together with PAF recall, F1, and balanced accuracy, are therefore more informative than accuracy alone.

Validation must also respect the data-generating unit. Splitting individual RR intervals or short windows from the same Holter recording across partitions would allow recording-specific information to cross the train-test boundary. The present protocol aggregates first and partitions recordings afterward. It uses a stratified 20% holdout, five-fold stratified cross-validation on the training data, and five fixed seeds.

Threshold selection is a separate decision from model ranking. A threshold that maximizes a generic metric may not match a screening objective in which missed PAF cases have a higher operational cost. The final SVC analysis therefore selected a threshold from out-of-fold training predictions using

\[
\mathrm{Cost}=5\times FN+FP.
\]

The ratio `C_FN:C_FP=5:1` is an internal screening policy. It is evaluated as a sensitivity analysis and is not presented as a clinical rule.

### 2.3 Traditional models and tabular foundation models

Tree ensembles, support vector machines, and linear models remain important baselines for biomedical tables. They can work with relatively few variables, expose different bias-variance trade-offs, and provide simpler computational or interpretive reference points. The RR literature includes support vector machines and ensemble methods, but comparisons across studies are confounded by different datasets and validation procedures [2] [3]. A controlled comparison on the same partitions is therefore needed.

Tabular foundation models use pretraining to perform in-context prediction on a new table. TabPFN was introduced as a model for small-to-medium tabular datasets and was evaluated against tree-based and simpler baselines. Its reported operating range includes datasets with up to 10,000 samples and 500 features, although the authors also describe inference-speed, memory, and scalability limitations [5]. These limits motivate measuring the behavior of a foundation model in the exact biomedical table rather than assuming that a general benchmark advantage transfers to the task.

TabICL extends this direction toward larger tabular datasets. It uses a two-stage architecture and synthetic pretraining to support classification with larger context sizes. Its authors report comparisons across the TALENT benchmark and describe a focus on scalability and inference efficiency [6]. In this project, TabICLv2 is used as the available open tabular foundation model under the same external split structure as the traditional baselines.

A foundation model can improve ranking performance while still requiring a separate threshold analysis. It can also score well on aggregate metrics while relying on features that are difficult to interpret or affected by signal quality. The evaluation therefore combines performance, paired comparisons, permutation importance, and a cost-sensitive operating point.

### 2.4 Research gap

The existing literature establishes three relevant facts. First, RR-derived information can support automated AF detection. Second, reported performance depends strongly on the dataset, representation, preprocessing, and validation design. Third, tabular foundation models are promising on small and medium-sized tables but have task-dependent computational and generalization limits.

The gap addressed here is the controlled evaluation of a tabular foundation model against traditional classifiers for a recording-level PAF classification task built from aggregated RR statistics. The study keeps the Holter recording as the unit of independence, uses the same repeated partitions for all models, reports metrics that reflect the 5% positive class, and separates ranking evaluation from threshold selection. It also examines whether the quality-related feature `noise_fraction` contributes useful predictive information and whether a cost-sensitive SVC operating point improves PAF recall.

## 3. Research questions and hypotheses

### 3.1 Primary research question

> Do tabular foundation models generalize better than optimized traditional models when classifying paroxysmal atrial fibrillation from per-recording aggregated RR-interval statistics?

### 3.2 Secondary research questions

1. Does TabICLv2 achieve higher ROC-AUC and average precision than Logistic Regression, KNN, SVC, and Random Forest under common repeated splits?
2. Are the observed model differences stable across the five seeds when the inferential unit is the paired repetition mean?
3. Which aggregated RR and quality-related features contribute most to holdout discrimination for linear and tree-based models?
4. Does selecting the SVC threshold with `C_FN:C_FP=5:1` increase PAF recall and reduce the observed cost relative to a fixed threshold of 0.50?

### 3.3 Hypotheses

**H1:** TabICLv2 will obtain higher mean ROC-AUC and average precision than the traditional baselines under the common repeated-split protocol.

**H2:** The magnitude and direction of the model differences will vary across metrics because threshold-dependent metrics respond to the operating point, while ROC-AUC and average precision evaluate ranking behavior.

**H3:** Features describing RR level, dispersion, and extrema will contribute more permutation importance than `noise_fraction` in the evaluated holdout.

**H4:** A threshold selected with `C_FN:C_FP=5:1` will increase PAF recall and lower the observed cost relative to the fixed threshold of 0.50, with a corresponding reduction in precision.

## 4. Target journal and editorial requirements

The proposed target journal is **Computers in Biology and Medicine**. Its scope includes special medical data-processing methods, clinical data processing, medical diagnosis, medical informatics, and biomedical engineering [7]. The project fits this scope because it evaluates an auditable computational method for Holter-derived cardiac data.

The current submission plan follows the journal guide in force at the time of drafting:

- submit an editable manuscript file, such as DOCX or LaTeX source, rather than PDF alone;
- provide a concise title, author names, affiliations, and a corresponding author on the title page;
- provide a factual abstract of no more than 250 words;
- provide 1–7 English keywords;
- provide 3–5 separate highlights, with each bullet limited to 85 characters;
- submit editable tables and cite each table in the text;
- provide figures as separate files and retain reproducible source data and code;
- include data availability, funding, competing-interest, authorship, and generative-AI declarations when applicable.

The journal guide also encourages a graphical abstract. The current repository already contains the comparative and cost figures needed for the manuscript body. A graphical abstract can be produced after the internal review of the title, contribution statement, and author list.

## References

[1]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11262392/ "Machine learning for detecting atrial fibrillation from ECGs: systematic review and meta-analysis"
[2]: https://doi.org/10.1371/journal.pone.0271596 "Accurate detection of atrial fibrillation events with R-R intervals from ECG signals"
[3]: https://doi.org/10.4103/jmss.jmss_4_22 "RR Interval-based Atrial Fibrillation Detection using Traditional and Ensemble Machine Learning Algorithms"
[4]: https://doi.org/10.6084/m9.figshare.28000112.v2 "10,000 RR Interval Data (9500 NAF & 500 PAF) from 24 h Holter recordings"
[5]: https://doi.org/10.1038/s41586-024-08328-6 "Accurate predictions on small data with a tabular foundation model"
[6]: https://arxiv.org/abs/2502.05564 "TabICL: A Tabular Foundation Model for In-Context Learning on Large Data"
[7]: https://www.sciencedirect.com/journal/computers-in-biology-and-medicine/publish/guide-for-authors "Computers in Biology and Medicine — Guide for authors"
