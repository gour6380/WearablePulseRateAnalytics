# Wearable Pulse Rate Analytics

> Signal-processing and clinical analytics project for estimating wearable pulse rate and studying resting-heart-rate trends.

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](#)
[![Notebook](https://img.shields.io/badge/Jupyter-Notebook-orange.svg)](#)
[![Status](https://img.shields.io/badge/Status-Completed-brightgreen.svg)](#)

## Overview

This project builds a pulse-rate estimation workflow for wrist-wearable sensor data and then applies heart-rate analytics to a clinical dataset. The first part estimates pulse rate from photoplethysmography (PPG) and 3-axis accelerometer signals while reducing motion artifacts caused by exercise. The second part computes resting heart rate from 24-hour heart-rate traces and analyzes age- and sex-related clinical trends.

The work combines classical signal processing, confidence-ranked evaluation, and clinical exploratory analysis. It is based on the Udacity AI for Healthcare wearable data project and uses the Troika and CAST/CRISDB datasets.

## Problem Statement

Wearable devices often estimate pulse rate from wrist PPG sensors, but motion during exercise can introduce strong frequency components that look similar to the heart-rate signal. A robust estimator needs to identify likely cardiac frequencies, avoid accelerometer-dominated motion artifacts, and provide a confidence score so downstream applications can choose higher-quality estimates.

After pulse-rate estimation, the project applies related heart-rate analytics to clinical data to examine whether resting heart rate varies by age group and sex.

## Key Highlights

- **Pulse-rate estimation**: Estimates pulse rate from wrist PPG and 3-axis accelerometer signals.
- **Motion-artifact handling**: Uses accelerometer spectral peaks to avoid selecting motion-dominated PPG frequencies when possible.
- **Confidence scoring**: Computes confidence from the concentration of PPG spectral energy near the selected pulse-rate frequency.
- **Clinical analysis**: Computes resting heart rate as the 5th percentile of each subject's 24-hour HR series.
- **Trend evaluation**: Compares resting-heart-rate patterns across age groups and sex using CAST/CRISDB data.

## Results

| Component | Result |
| --- | --- |
| Pulse-rate algorithm metric | 10.29 BPM mean absolute error at 90% availability |
| Troika training data used | 12 signal/reference trial pairs |
| Troika sampling rate | 125 Hz |
| Pulse-rate estimate cadence | Every 2 seconds |
| CAST/CRISDB subjects analyzed | 1,537 subjects |
| CAST/CRISDB sex distribution | 277 female, 1,260 male |
| Resting HR definition | 5th percentile of each 24-hour HR series |

Clinical summary:

- Female subjects showed slightly higher average within-age-group resting-HR variation than male subjects: 13.38 BPM vs. 13.04 BPM.
- Women had higher mean resting heart rate than men from age groups 40-44 through 60-64.
- Men had slightly higher mean resting heart rate in the 65-69, 70-74, and 75-79 age groups.
- The expected trend of resting heart rate increasing into middle age and decreasing later was more visible for women than men, but the conclusion is limited by imbalanced age and sex group sizes.

## Dataset

### Troika

The Troika dataset contains wrist sensor recordings collected during intensive exercise. Each trial includes:

- PPG signal
- Accelerometer x, y, and z signals
- Reference pulse-rate values

The project uses 12 matching `DATA_*.mat` and `REF_*.mat` file pairs from `part_1/datasets/troika/training_data`.

### CAST / CRISDB

The clinical analysis uses the CAST RR Interval Sub-Study Database from PhysioNet. The included CRISDB files contain approximately 24 hours of heart-rate data per subject, sampled at 1 Hz, plus metadata for subject ID, age group, and sex.

The project analyzes 1,537 subject files from `part_2/datasets/crisdb`.

## Methodology

### Part 1: Pulse-Rate Algorithm

1. Load Troika signal and reference files.
2. Bandpass filter PPG and accelerometer signals from 40-240 BPM.
3. Compute spectrograms using 8-second windows with 6-second overlap.
4. Identify dominant PPG and accelerometer frequency peaks in each window.
5. Prefer a strong PPG peak that does not overlap with the strongest accelerometer peaks.
6. Smooth sudden pulse-rate jumps using recent estimates.
7. Compute confidence as local spectral energy near the selected frequency divided by total PPG spectral energy.
8. Evaluate mean absolute error at 90% availability.

Pipeline:

```text
PPG + accelerometer signals -> bandpass filtering -> spectrograms -> peak selection
-> motion-artifact rejection -> pulse-rate estimates + confidence -> availability-ranked MAE
```

### Part 2: Clinical Application

1. Load CAST/CRISDB heart-rate arrays and metadata.
2. Compute resting heart rate as the 5th percentile of each subject's 24-hour heart-rate series.
3. Join resting heart rate with age group and sex metadata.
4. Plot and summarize sample counts by sex and age group.
5. Compare mean resting heart rate and variation across age groups and sex.

Pipeline:

```text
24-hour HR arrays + metadata -> resting HR computation -> age/sex grouping
-> summaries and plots -> clinical trend interpretation
```

## Tech Stack

**Languages and tools**

- Python 3.13
- Jupyter Notebook
- Git and GitHub

**Libraries**

- NumPy
- SciPy
- pandas
- matplotlib
- seaborn

## Project Structure

```text
WearablePulseRateAnalytics/
├── README.md
├── ppg_mechanics.png
├── error_vs_availability.png
├── heart-rate-age-reference-chart.jpg
├── part_1/
│   ├── pulse_rate_starter.ipynb
│   ├── unit_test.ipynb
│   ├── unit_test.pdf
│   ├── passed.png
│   └── datasets/
│       └── troika/
│           └── training_data/
├── part_2/
│   ├── clinical_app_starter.ipynb
│   ├── clinical_part2_numbers_check.py
│   ├── heart-rate-age-reference-chart.jpg
│   └── datasets/
│       └── crisdb/
└── .gitignore
```

## Setup

Clone the repository:

```bash
git clone https://github.com/gour6380/WearablePulseRateAnalytics.git
cd WearablePulseRateAnalytics
```

Create and activate a Python 3.13 environment:

```bash
python3.13 -m venv env
source env/bin/activate
```

Install dependencies:

```bash
python -m pip install numpy scipy matplotlib pandas seaborn jupyter
```

## How to Run

Open the pulse-rate algorithm notebook:

```bash
jupyter notebook part_1/pulse_rate_starter.ipynb
```

Inside the notebook, run all cells and call:

```python
evaluate()
```

Open the clinical application notebook:

```bash
jupyter notebook part_2/clinical_app_starter.ipynb
```

Run the standalone clinical validation helper:

```bash
python3 part_2/clinical_part2_numbers_check.py --data-dir part_2/datasets/crisdb
```

## Expected Outputs

- `part_1/pulse_rate_starter.ipynb`: pulse-rate algorithm implementation, write-up, and aggregate evaluation result.
- `part_1/unit_test.ipynb`: unit-test-ready version of the pulse-rate algorithm.
- `part_1/passed.png`: screenshot showing the algorithm passed the project test.
- `part_2/clinical_app_starter.ipynb`: clinical resting-heart-rate analysis and conclusion.
- `part_2/clinical_part2_numbers_check.py`: reproducible numerical checks for the clinical write-up.

## Limitations

- The pulse-rate algorithm is evaluated on the available Troika training data and the project unit-test workflow; performance may vary on new sensors, activities, and subject populations.
- The clinical analysis uses post-myocardial-infarction CAST subjects, so trends may not generalize to the broader healthy population.
- CAST/CRISDB age and sex groups are imbalanced, especially for female subjects in some age ranges.
- Resting heart rate is estimated from heart-rate time series using a percentile heuristic rather than sleep labels or direct resting-state annotations.

## Future Improvements

- Add activity-specific error analysis for the pulse-rate algorithm.
- Package the notebook logic into reusable Python modules and add automated tests.
- Add a `requirements.txt` or lockfile for reproducible setup.
- Use richer clinical metadata such as medication, fitness, sleep, disease state, and activity context.
- Validate resting-heart-rate trends on a larger and more balanced wearable dataset.

## Acknowledgements and Citations

- Zhilin Zhang, Zhouyue Pi, and Benyuan Liu, "TROIKA: A General Framework for Heart Rate Monitoring Using Wrist-Type Photoplethysmographic Signals During Intensive Physical Exercise," IEEE Transactions on Biomedical Engineering, 2015.
- Stein PK, Domitrovich PP, Kleiger RE, Schechtman KB, and Rottman JN. "Clinical and demographic determinants of heart rate variability in patients post myocardial infarction: insights from the Cardiac Arrhythmia Suppression Trial (CAST)." Clinical Cardiology, 2000.
- Goldberger AL, Amaral LAN, Glass L, Hausdorff JM, Ivanov PCh, Mark RG, Mietus JE, Moody GB, Peng C-K, and Stanley HE. "PhysioBank, PhysioToolkit, and PhysioNet: Components of a New Research Resource for Complex Physiologic Signals." Circulation, 2003.
