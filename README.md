# MARSOCH — Machine Learning Repository to Social Histories

MARSOCH is a reference dataset for **classifying the communicative profile of children with Autism Spectrum Disorder (ASD)** and for **specifying Social Stories suited to that profile**. It integrates two clinical instruments:

- **PROC** (*Protocolo de Observação Comportamental*, Behavioral Observation Protocol; Zorzi & Hage, 2004), which assesses communicative skills, language comprehension, and cognitive development in children aged 12 to 48 months;
- the **Communication Matrix** (Rowland), which classifies expressive communication into seven levels, from pre-intentional behavior to language.

Version 2 adds a **sensory profile**, based on Dunn's quadrants and on reactivity in five sensory modalities (DSM-5). It also provides a **Social Story specification** (`hs_*` columns), which serves as the input to the generative module of the PROTEA-M framework. The dataset is **scenario-agnostic**: it describes only the child, and the scenario (a flood, a fire, an evacuation, a doctor's visit, etc.) is chosen in the generative module. To the best of our knowledge, no other structured dataset in the literature integrates the PROC with the Communication Matrix and is organized for machine learning.

> **Status (v2.2.1):** 3,500 **synthetic** records. The generation rules are derived from the literature and applied computationally. The dataset, in its current version, was **validated and approved by specialists**; the domain model (`marsoch.csv`) was validated by specialists at the Ninho Clínica Infantil Multidisciplinar. The PROC item scores follow a transcription of the official form, and the summation rule of each subsection was chosen as the only rule that reproduces the printed maximum scores (codebook, Section 14).

> **Language note:** this README is in English. Column names, category values, the text version of the dataset, and the codebook are in Brazilian Portuguese, the language of the clinical instruments.

## Contents

| File | Description |
|---|---|
| `marsoch.csv` | Validated domain model: the accepted values for each column. **Source file; never modified by the scripts.** |
| `v2/marsoch_v2.csv` | **The dataset**: 3,500 records with numeric columns (only `id` is text); comma-separated, UTF-8 |
| `v2/marsoch_v2_texto.xlsx` | The same dataset in **text form** (same children and `id`s; each code is replaced by its full category label), as an Excel spreadsheet already split into columns, with a frozen header and filters, for human reading and clinical review. The conversion is one-to-one and reversible (codebook, Section 1.1). Use the numeric CSV for machine learning. |
| `v2/codebook.md` | Detailed data dictionary: every variable, code, design decision, generation rule, and scientific source; reference results; JSON mappings |
| `gerar_marsoch_v2.py` | Generates `v2/marsoch_v2.csv` and `v2/marsoch_v2_texto.xlsx`, and calls `codebook_v2.py` (standard library only; fixed seed 20261129; byte-for-byte identical output) |
| `gerar_marsoch.py` | v1 rules (item categories, Communication Matrix behaviors, context, speech use by level, and the PROC-to-Matrix crosswalk table), **imported by v2** (do not delete). The PROC items and scoring introduced in v2.1 are in `gerar_marsoch_v2.py`. |
| `codebook_v2.py` | Writes `v2/codebook.md` |
| `validar_marsoch_v2.py` | Integrity checks and reference models; writes `validacao_v2.json` (requires `numpy`, `scipy`, and `scikit-learn`) |
| `validacao_v2.json` | Results of the latest validation run, read by the codebook generator |
| `requirements-validacao.txt` | Dependencies for the validation script |

## Composition and balance

- `nivel_matriz` (Communication Matrix level, 1–7): **500 records per level**.
- `fold` (1–5): 100 records per level in each fold. It implements the thesis protocol: in each outer round *k*, the test set is `fold == k` (20%, 700 records) and the outer training set is the remaining folds (80%, 2,800 records). The inner cross-validation (K_in = 3) and the split of the outer training set into D_fit (64% of the data) and D_cal (16%, calibration) are performed by the training code and are not stored in the dataset. For a single split, use `fold == 5` as the test set.
- `subconjunto_binario == 1` (binary subset): 375 records from each of levels I–IV and all records from levels V–VII, that is, **1,500 pre-symbolic × 1,500 symbolic** records, also balanced across folds.

## Tasks

| Task | Target | Rows | Do not use as input |
|---|---|---|---|
| Matrix level (main task, ordinal) | `nivel_matriz` | all | `alvo_binario`, `canal_comunicacao`, `proc_*`, `hs_*`, `fold`, `subconjunto_binario`, `id` |
| Pre-symbolic vs. symbolic (CEFC) | `alvo_binario` | `subconjunto_binario == 1` | the same columns, plus `nivel_matriz` |
| PROC score regression | `proc_total` (or one area score) | all | the remaining `proc_*` columns, the targets, `hs_*` |
| Communication channel | `canal_comunicacao` | all | `usa_oralidade`, `nivel_matriz`, `alvo_binario`, `proc_*`, `hs_*` |

The level tasks use **83 input variables**: demographics; dialogic skills (including communicative intent); communicative functions; speech use and means of communication (gestures, vocalizations, and verbal means); 38 behaviors; comprehension; object manipulation; symbolism; play organization; gestural and vocal imitation; PROC summary ratings; context; and the sensory profile. The codebook (Section 4) marks which inputs determine the level and which are irrelevant to it (sex, setting, communication partner, and the sensory profile). These labels provide a ground-truth reference for evaluating explanations with CEFC.

The `hs_*` columns are not inputs. They are the **output** consumed by the generative module: visual representation, amount of text, actions per instruction, number of panels, adult mediation, auditory, visual, tactile, vestibular, and oral/olfactory restrictions, safety reinforcement, and a self-regulation panel. They are written in general terms, and the generative module applies each restriction to the stimuli of the chosen scenario (for example, the auditory restriction applies both to a flood siren and to a fire alarm). Situation-specific information (the steps of the scenario, the stimuli present, the child's specific fears, and who accompanies the child) is not part of the dataset; it is a parameter of the generative module (codebook, Section 15). The clinical evaluation planned in the thesis covers only the flood scenario. In production, these columns are recomputed from the predicted level. When CEFC withholds the explanation (ABSTAIN), the conservative format is used: the predicted level minus one, with all sensory restrictions enabled and full adult mediation. See Sections 15 and 18 of the codebook for details.

## Reference results (cross-validation using the `fold` column)

| Model | Accuracy, 7 levels | Accuracy, binary |
|---|---|---|
| Gradient boosting (HistGB) | 0.950 | 0.986 |
| Logistic regression | 0.949 | 0.992 |
| RBF SVM (thesis) | 0.945 | 0.991 |
| Random forest | 0.938 | 0.981 |
| ELM ensemble (thesis) | 0.929 | 0.990 |
| Decision tree (thesis) | 0.883 | 0.970 |
| kNN, k = 7 (thesis) | 0.838 | 0.976 |

In the seven-level task, errors occur between adjacent levels (quadratic weighted kappa ≥ 0.98). In the binary task, all models score between 0.970 and 0.992. Integrity was verified: no empty cells, no duplicate profiles, and no violations of the coherence rules. Because the data are synthetic, these results are intended for comparing methods, not for estimating clinical performance.

## Reproducing the dataset

```bash
python gerar_marsoch_v2.py                               # generates v2/marsoch_v2.csv, v2/marsoch_v2_texto.xlsx, and v2/codebook.md
pip install -r requirements-validacao.txt
python -X utf8 validar_marsoch_v2.py                     # generates validacao_v2.json
python gerar_marsoch_v2.py                               # (optional) regenerates the codebook with the new results
```

## Version history

- **v2.2.1 (2026-11-28):** removed columns that no model uses and that could cause confusion: `particao` (duplicated `fold == 5`), `nivel_matriz_regra` (a second, rule-based level that could be mistaken for the true level; it can be recomputed from `proc_total`), and, in the text version, "Versão da base" and "Status da revisão clínica" (the version and review status are documented here and in the codebook). All other values are unchanged. Current official release.
- **v2.2.0 (2026-11-28):** new column `hs_restricao_oral` (smells and tastes in the scenario, for children with `reat_oral` = hyper-reactive); the safety reinforcement now also applies to routine situations ("safe or expected behavior"); the codebook lists the scenario parameters that the generative module must receive. All other values are identical to v2.1.
- **v2.1.0 (2026-11-28):** PROC item scores follow the official form (70/60/70); PROC items added: communicative intent, gestural and vocal imitation, and two-word utterances; gestures and vocalizations split into separate columns; verbal comprehension distinguishes one-step instructions with and without gestures; scenario-agnostic `hs_*` specification.
- **v2.0.0 (2026-11-28):** 3,500 records; sensory profile; `hs_*` specification; seven-level and binary targets; codebook with sources; approximate PROC scores.
- **v1.0.0 (2026-11-28):** 200 records without a sensory profile. Superseded by v2 and removed; it can be regenerated with `python gerar_marsoch.py`.

## How to cite

Souza, D. M. *MARSOCH: A Reference Dataset for Classifying the Communicative Profile of Children with ASD by Integrating the PROC and the Communication Matrix* (v2.2.1). Doctoral thesis, PPGEC/UPE, 2027.
