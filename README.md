# MIMIC-IV Language Analysis

This repository contains code for analyzing healthcare utilization and length of stay outcomes by patient language (English vs Spanish) using MIMIC-IV data.

## Data Sources and Cohort Construction

We used two relational tables from the hospital EHR: an admissions-level table (`admissions.csv`) and an emergency department (ED) visit table (`edstays.csv`). Both tables contained a unique patient identifier (`subject_id`) and a preferred language field.

All language entries were converted to lowercase for harmonization. We then restricted the cohort to patients whose recorded language in the admissions table was either English or Spanish. Patients with any other language, or with missing language information, were excluded.

For each patient, we derived a single language label from the admissions table by selecting the first recorded language value associated with that `subject_id`. This per-patient language label was then mapped onto the ED stays table via `subject_id`, so that all ED visits for a given patient inherited that patient's language designation. ED visits for which the corresponding `subject_id` did not map to an English or Spanish label in the admissions table were excluded from further analysis.

All downstream analyses were conducted at the patient level and were restricted to individuals categorized as English- or Spanish-speaking.

## Utilization Outcomes

### Inpatient admissions

From the admissions table, we calculated the total number of inpatient admissions per patient. Specifically, we grouped records by `subject_id` and counted the number of admissions associated with each patient. This yielded a patient-level variable `admissions_count`, representing the cumulative number of hospital admissions for that subject during the study period.

### Emergency department utilization

From the ED visits table, we similarly calculated the total number of ED stays per patient. ED records were grouped by `subject_id`, and the number of distinct ED visits was counted to produce a patient-level `edstays_count` variable.

For both outcomes, we retained the associated language label (English vs Spanish) at the patient level, enabling comparison of utilization patterns by language group.

## Length of Stay (LOS) Outcomes

### Per-stay length of stay

Length of stay (LOS) was calculated separately for ED visits and hospital admissions:

- **ED LOS**: For each ED stay, LOS in days was computed as the time difference between ED arrival (`intime`) and ED departure (`outtime`), converted from seconds to days.

- **Inpatient LOS**: For each admission, LOS in days was calculated as the time difference between admission time (`admittime`) and discharge time (`dischtime`), again converted from seconds to days.

Datetime fields were first parsed into standardized datetime objects. Records with missing timestamps or with negative LOS values (e.g., due to data entry or timing inconsistencies) were excluded from LOS analyses.

### Per-patient mean LOS

To obtain a patient-level summary, we computed the mean LOS per patient separately for ED and inpatient stays:

- For ED, we grouped the valid ED stay records by `subject_id` and language, then calculated the mean ED LOS for each patient.

- For inpatient admissions, we grouped valid admission records by `subject_id` and language and calculated the mean inpatient LOS per patient.

This produced two continuous patient-level variables: mean ED LOS (days) and mean inpatient LOS (days), each associated with a language group (English vs Spanish).

## Descriptive Statistics

We summarized per-patient utilization and LOS outcomes by language group. For each language (English and Spanish), we reported:

- the mean,
- the median, and
- the number of patients (sample size)

for:

- `admissions_count`,
- `edstays_count`,
- mean ED LOS (days), and
- mean inpatient LOS (days).

## Statistical Analysis

To compare English- and Spanish-speaking patients, we performed two-sample t-tests with unequal variances (Welch's t-test) for each continuous patient-level outcome:

1. **Admissions per patient**: English vs Spanish `admissions_count`.
2. **ED stays per patient**: English vs Spanish `edstays_count`.
3. **Mean ED LOS per patient**: English vs Spanish mean ED LOS.
4. **Mean inpatient LOS per patient**: English vs Spanish mean admission LOS.

For each comparison, we extracted the test statistic (t-value), p-value, and group sample sizes. All tests were two-sided with a conventional significance threshold of α = 0.05. We interpreted p-values < 0.05 as evidence of a statistically significant difference between language groups for the outcome of interest.

## Data Visualization

To visualize differences by language group, we generated box-and-whisker plots for each patient-level outcome (admissions per patient, ED stays per patient, mean ED LOS, mean inpatient LOS).

- The x-axis indicated language group (English, Spanish).
- The y-axis indicated the corresponding continuous outcome.
- For each group, the box represented the interquartile range (IQR), with a horizontal line at the median.
- Whiskers were limited to the 5th and 95th percentiles to reduce the visual influence of extreme outliers.
- The y-axis was further truncated at approximately the 98th percentile of the overall distribution to minimize the impact of extreme values on the plotting scale, while preserving the central distribution.

Where the Welch's t-test yielded a statistically significant difference (p < 0.05), we annotated the plot with a bracket spanning the two language groups and an asterisk notation indicating the significance level (* for p < 0.05, ** for p < 0.01, *** for p < 0.001). A small textual annotation identified the statistical test used.

## Requirements

The analysis requires the following Python packages:

- `pandas`
- `seaborn`
- `matplotlib`
- `scipy`
- `numpy`

## Usage

1. Ensure that `admissions.csv` and `edstays.csv` are in the same directory as `main.py`.
2. Run the analysis:

```bash
python main.py
```

The script will:
- Process the data and filter to English/Spanish speakers
- Calculate utilization and LOS outcomes
- Print descriptive statistics and t-test results to the console
- Generate four boxplot figures (saved as both PNG and PDF):
  - `admissions_per_patient_boxplot.png`
  - `edstays_per_patient_boxplot.png`
  - `mean_ed_los_per_patient_boxplot.png`
  - `mean_admissions_los_per_patient_boxplot.png`

