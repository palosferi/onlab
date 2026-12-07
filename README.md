# Tor Website Fingerprinting – Project Summary

## Project Goal
This project investigates and compares classical Machine Learning (Random Forest) and Deep Learning (Triplet MLP) approaches for Tor website fingerprinting. The evaluation is conducted under four main scenarios to simulate real-world conditions:
* **Baseline Tor traffic:** Standard Tor browser routing within a closed-world setting.
* **Obfs4-obfuscated traffic:** Tor traffic masked by the obfs4 pluggable transport.
* **Zero-shot setting:** Models trained purely on baseline traffic but tested against obfs4 traffic to measure domain generalization.
* **Open-World Setting:** Introduces an "Other" category containing traffic from unmonitored websites to test the model's ability to handle unknown, real-world traffic.

## Szakdolgozat (BSc, 2026/27/1) – ezen az ágon

**Mélytanulás-alapú weboldal-ujjlenyomatozás általánosítása a Tor hálózaton**
(Pálos Ferenc, konzulens: dr. Sonkoly Balázs, BME TMIT).

A Deep Fingerprinting (DF) támadást vizsgálja három Tor-kapcsolódási mód
(baseline, obfs4, Snowflake) között, valódi Tor Browserrel, saját gyűjtésű,
összefésült adathalmazokon (S2, tb-main), zárt és nyílt világban. A dolgozat
forrása a `szakdolgozat/` mappában van (`latexmk -xelatex thesis.tex`), a
fájlok szerepét a dolgozat „Forráskód” függeléke sorolja fel.

| Lépés | Fájl |
|---|---|
| Gyűjtés (Tor Browser, három kar, ütemezés, rögzítés) | `scripts/collection/collect_tb.py`, `run_tb.sh` |
| Tor-példányok, saját obfs4-híd | `scripts/collection/setup_tor_instances.sh`, `setup_obfs4_bridge.sh` |
| Oldalhalmazok (Tranco) | `scripts/collection/build_site_lists.py`, `scripts/collection/sites/` |
| pcap → csomagonkénti CSV | `src/extract_tb_features.py` |
| DF modell, cellás bemenet, időrendi felosztás | `src/df_model.py`, `src/df_dataset.py` |
| Kiértékelés (átvitel, leave-one-out, pooled, háttérfül, nyílt világ; R1–R4) | `src/evaluate_transport.py`, `src/evaluate_budget.py` |
| Forgalmi elemzés, ábrák | `src/transport_traffic.py`, `src/thesis_figures.py` |
| Eredmények | `figures/*.json`, `figures/thesis/*.pdf` |

A rögzített forgalom (pcap) és a saját híd címe szándékosan nincs a tárolóban.
Az alábbi részek a tavaszi önálló laboratórium (önlab) leírását tartalmazzák.

## Data Availability
The underlying dataset consisting of 2,300 anonymized network traffic traces and their respective engineered features is publicly available on Zenodo:
* **Dataset Repository:** [Zenodo Record 20493234](https://doi.org/10.5281/zenodo.20493234)
* **Citation Metadata:** Use this permanent link/DOI within the thesis methodology and bibliography when referencing the benchmark traffic profiles.

## Methodology
The pipeline utilizes the following techniques for feature extraction and model training:
* **Feature Representation:** Extracts 21 engineered aggregate flow features per traffic sample, but statically selects and trains on only the top 10 features.
* **Feature Scope:** The 21 extracted features include total/incoming/outgoing packet counts, byte statistics, in/out ratios, inter-arrival time statistics (mean, std, median, 90th percentile), packet size statistics, duration, and direction changes.
* **Data Splitting:** Employs a stratified train/test split to maintain class distributions.
* **Random Forest Setup:** Utilizes 300 estimators and a stabilized top-10 feature selection process evaluated across multiple random seeds.
* **Deep Learning Setup:** Employs a Triplet MLP model trained on the top 10 aggregate features using Triplet Margin Loss over 30 epochs (with standardization, BatchNorm, and Dropout). The resulting embeddings are then classified using a K-Nearest Neighbors (k=5) classifier.

## Results Summary
The models are evaluated using accuracy and macro-F1 metrics based on the shared features track.

**Open-World Scenarios (Random Forest vs. Deep Learning):**
* Open-World Baseline: 80.93% Accuracy (RF) | 62.00% Accuracy (DL)
* Open-World Obfs4: 74.10% Accuracy (RF) | 48.90% Accuracy (DL)
* Open-World Zero-Shot: 22.73% Accuracy (RF) | 27.27% Accuracy (DL)

**Closed-World Scenarios (Random Forest vs. Deep Learning):**
* Standard Baseline: 80.44% Accuracy (RF) | 61.19% Accuracy (DL)
* Standard Obfs4: 73.33% Accuracy (RF) | 50.64% Accuracy (DL)
* Standard Zero-Shot: 15.08% Accuracy (RF) | 23.01% Accuracy (DL)

*(Note: Zero-shot fingerprinting remains challenging and yields low accuracy across both models due to the heavy domain shift introduced by obfuscation. The Triplet MLP shows better domain generalization in both standard and open-world zero-shot scenarios compared to the Random Forest.)*