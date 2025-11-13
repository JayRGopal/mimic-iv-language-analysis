# admissions_language_analysis.py

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import ttest_ind
import numpy as np

# --------------------------------------------------------
# Load Data
# --------------------------------------------------------
admissions = pd.read_csv("admissions.csv")
edstays = pd.read_csv("edstays.csv")

# --------------------------------------------------------
# Convert language columns to lowercase everywhere
# --------------------------------------------------------
admissions['language'] = admissions['language'].str.lower()
edstays = edstays.copy()

# --------------------------------------------------------
# Filter admissions to only english and spanish
# --------------------------------------------------------
admissions = admissions[admissions['language'].isin(['english', 'spanish'])]

# Prepare mapping from subject_id to language (from admissions)
subject_language = admissions[['subject_id', 'language']].drop_duplicates(subset=['subject_id'])
subject_to_language = subject_language.set_index('subject_id')['language']

# Add language info to edstays
edstays['language'] = edstays['subject_id'].map(subject_to_language)
edstays = edstays[edstays['language'].isin(['english', 'spanish'])]

# Warn if missing language
missing_lang = edstays['language'].isna().sum()
if missing_lang > 0:
    print(f"WARNING: {missing_lang} edstays rows with subject_id not mapped to english/spanish in admissions.")

# --------------------------------------------------------
# Compute admissions count per patient, only english & spanish
# --------------------------------------------------------
adm_per_patient = admissions.groupby('subject_id').agg({
    "language": "first"
})
adm_per_patient['admissions_count'] = admissions.groupby('subject_id').size()

# Compute ed stays count per patient, only english & spanish
ed_per_patient = edstays.groupby('subject_id').agg({
    "language": "first"
})
ed_per_patient['edstays_count'] = edstays.groupby('subject_id').size()

# --------------------------------------------------------
# Print per-patient statistics ONLY for english and spanish
# --------------------------------------------------------
print('\n========== Per-patient statistics by language (english/spanish only) ==========')

adm_stats = adm_per_patient.groupby('language')['admissions_count'].agg(['median', 'mean', 'count'])
print("\nAdmissions per patient by language:")
print(adm_stats.loc[['english', 'spanish']])

ed_stats = ed_per_patient.groupby('language')['edstays_count'].agg(['median', 'mean', 'count'])
print("\nED stays per patient by language:")
print(ed_stats.loc[['english', 'spanish']])

# --------------------------------------------------------
# T-TESTS: Compare english and spanish in admissions_count and edstays_count
# --------------------------------------------------------
from scipy.stats import ttest_ind

adm_eng = adm_per_patient[adm_per_patient['language'] == 'english']['admissions_count']
adm_esp = adm_per_patient[adm_per_patient['language'] == 'spanish']['admissions_count']
ed_eng = ed_per_patient[ed_per_patient['language'] == 'english']['edstays_count']
ed_esp = ed_per_patient[ed_per_patient['language'] == 'spanish']['edstays_count']

adm_t, adm_p = ttest_ind(adm_eng, adm_esp, equal_var=False)
ed_t, ed_p = ttest_ind(ed_eng, ed_esp, equal_var=False)

print("\n------ Two-sample t-test results (english vs spanish) ------")
print(f"Admissions per patient: t={adm_t:.4f}, p-value={adm_p:.4g}, n_english={len(adm_eng)}, n_spanish={len(adm_esp)}")
print(f"ED stays per patient:  t={ed_t:.4f}, p-value={ed_p:.4g}, n_english={len(ed_eng)}, n_spanish={len(ed_esp)}")

if adm_p < 0.05:
    print("\n>>> There is a statistically significant difference in number of admissions per patient between english and spanish groups.")
else:
    print("\n>>> There is NO statistically significant difference in number of admissions per patient between english and spanish groups.")

if ed_p < 0.05:
    print(">>> There is a statistically significant difference in number of ED stays per patient between english and spanish groups.")
else:
    print(">>> There is NO statistically significant difference in number of ED stays per patient between english and spanish groups.")

# --------------------------------------------------------
# Box/Whisker Plots (IMPROVED: y-limits, less emphasis on outliers, stat sig star brackets)
#                   (NO individual points)
#                   (Language axis labels: English, Spanish)
#                   (Emergency Department spelled out)
# --------------------------------------------------------
sns.set_theme(style="whitegrid")

def plot_box_with_stars(
    data, 
    x, 
    y, 
    pvalue, 
    stat_label,
    filename, 
    palette="pastel", 
    ylab=None, 
    title=None,
    xtick_labels=None
):
    plt.figure(figsize=(7, 5))
    boxprops = dict(linewidth=2, color='black')
    whiskerprops = dict(linewidth=2, color='black')

    # Draw the boxplot (NO stripplot overlay)
    ax = sns.boxplot(
        data=data, x=x, y=y, palette=palette,
        boxprops=boxprops, 
        whiskerprops=whiskerprops, 
        medianprops={"color":"red", "linewidth":2},
        flierprops={"markerfacecolor": "gray", "markersize":4, "alpha": 0.25},
        showcaps=True,
        showfliers=True, 
        width=0.5,
        whis=[5,95], # show whiskers at 5th/95th percentile
    )
    
    # Set y-limits based on underlying distributions, trim to 98th percentile to minimize extreme outliers on plot
    yvals = data[y]
    upper = np.percentile(yvals, 98)
    lower = 0  # never negative for these counts
    plt.ylim(lower, upper + 1)

    # Professional labels
    if title:
        plt.title(title, fontsize=19, fontweight='bold', pad=14)
    plt.xlabel("Language", fontsize=16, fontweight='bold')
    plt.ylabel(ylab if ylab else y, fontsize=16, fontweight='bold')
    if xtick_labels is not None:
        plt.xticks([0, 1], xtick_labels, fontsize=14)
    else:
        plt.xticks(fontsize=14)
    plt.yticks(fontsize=13)

    # Draw the significance bracket and stars if p < 0.05
    if pvalue < 0.05:
        # location of two bars in x-axis
        x1, x2 = 0, 1
        y_max = np.percentile(yvals, 97) + 0.9 if len(yvals) > 0 else max(ax.get_yticks())*0.9
        h = (upper - lower) * 0.04  # height of bracket
        
        # Drawing the bracket
        plt.plot([x1, x1, x2, x2], [y_max, y_max + h, y_max + h, y_max], color="black", linewidth=2)

        # Stars for significance
        if pvalue < 0.001:
            stars = "***"
        elif pvalue < 0.01:
            stars = "**"
        else:
            stars = "*"
        plt.text(
            (x1 + x2)/2, y_max + h + 0.10, stars, 
            ha='center', va='bottom', color="black", fontsize=22, fontweight='bold'
        )
        # Small annotation for stat test at the right/top corner (optional, for professional usage)
        plt.text(
            1.05, y_max + h, stat_label, 
            ha='left', va='bottom', color="gray", fontsize=11, fontstyle='italic', transform=ax.get_yaxis_transform())
    
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.savefig(filename.replace('.png', '.pdf'))
    plt.show()

# Ensure axis labels use English/Spanish
def get_axis_labels(index_vals):
    label_map = {'english': 'English', 'spanish': 'Spanish'}
    # Handle pandas Index or list
    return [label_map.get(val, val.title()) for val in index_vals]

_plot_admissions_data = adm_per_patient[adm_per_patient['language'].isin(['english', 'spanish'])].copy()
_plot_admissions_data['language'] = _plot_admissions_data['language'].map({'english': 'English', 'spanish': 'Spanish'})

_plot_ed_data = ed_per_patient[ed_per_patient['language'].isin(['english', 'spanish'])].copy()
_plot_ed_data['language'] = _plot_ed_data['language'].map({'english': 'English', 'spanish': 'Spanish'})

# --- Admissions boxplot ---
plot_box_with_stars(
    data=_plot_admissions_data,
    x="language",
    y="admissions_count",
    pvalue=adm_p,
    stat_label="Welch's t-test",
    filename="admissions_per_patient_boxplot.png",
    ylab="Admissions per Patient",
    title="Admissions per Patient: English vs Spanish",
    xtick_labels=["English", "Spanish"]
)

# --- Emergency Department stays boxplot ---
plot_box_with_stars(
    data=_plot_ed_data,
    x="language",
    y="edstays_count",
    pvalue=ed_p,
    stat_label="Welch's t-test",
    filename="edstays_per_patient_boxplot.png",
    ylab="Emergency Department Stays per Patient",
    title="Emergency Department Stays per Patient: English vs Spanish",
    xtick_labels=["English", "Spanish"]
)

# ================================
# LENGTH OF STAY ANALYSIS STARTS HERE
# ================================

# For ED: length of stay (days, float) = (outtime - intime).total_seconds() / (3600*24)
# For Admissions: length of stay (days, float) = (dischtime - admittime).total_seconds() / (3600*24)

# Convert columns to datetime
edstays['intime'] = pd.to_datetime(edstays['intime'])
edstays['outtime'] = pd.to_datetime(edstays['outtime'])
admissions['admittime'] = pd.to_datetime(admissions['admittime'])
admissions['dischtime'] = pd.to_datetime(admissions['dischtime'])

# Compute ED length of stay per stay (drop nans)
edstays['ed_los_days'] = (edstays['outtime'] - edstays['intime']).dt.total_seconds() / (3600.0 * 24)
edstays_valid = edstays.dropna(subset=['ed_los_days', 'language', 'subject_id'])
edstays_valid = edstays_valid[edstays_valid['ed_los_days'] >= 0]

# Compute mean ED length of stay per PATIENT
ed_los_per_patient = edstays_valid.groupby(['subject_id', 'language'])['ed_los_days'].mean().reset_index()

# Compute Admissions length of stay per stay
admissions['adm_los_days'] = (admissions['dischtime'] - admissions['admittime']).dt.total_seconds() / (3600.0 * 24)
admissions_valid = admissions.dropna(subset=['adm_los_days', 'language', 'subject_id'])
admissions_valid = admissions_valid[admissions_valid['adm_los_days'] >= 0]

# Compute mean Admissions length of stay per PATIENT
adm_los_per_patient = admissions_valid.groupby(['subject_id', 'language'])['adm_los_days'].mean().reset_index()

# Now prep for plotting: Use the same language mapping as previous
adm_los_per_patient['language_label'] = adm_los_per_patient['language'].map({'english': 'English', 'spanish': 'Spanish'})
ed_los_per_patient['language_label'] = ed_los_per_patient['language'].map({'english': 'English', 'spanish': 'Spanish'})

# --- Summary statistics ---
def summary_los(df, los_col, lang_col):
    stats = df.groupby(lang_col)[los_col].agg(['mean', 'median', 'count'])
    return stats

print('\n========== Mean LENGTH OF STAY per patient by language (ED) ==========')
print(summary_los(ed_los_per_patient, 'ed_los_days', 'language'))

print('\n========== Mean LENGTH OF STAY per patient by language (Admissions) ==========')
print(summary_los(adm_los_per_patient, 'adm_los_days', 'language'))

# --- T-tests on per-patient means ---
ed_los_eng = ed_los_per_patient[ed_los_per_patient['language'] == 'english']['ed_los_days']
ed_los_esp = ed_los_per_patient[ed_los_per_patient['language'] == 'spanish']['ed_los_days']
adm_los_eng = adm_los_per_patient[adm_los_per_patient['language'] == 'english']['adm_los_days']
adm_los_esp = adm_los_per_patient[adm_los_per_patient['language'] == 'spanish']['adm_los_days']

edlos_t, edlos_p = ttest_ind(ed_los_eng, ed_los_esp, equal_var=False)
admlos_t, admlos_p = ttest_ind(adm_los_eng, adm_los_esp, equal_var=False)

print("\n------ Two-sample t-test results for MEAN LENGTH OF STAY (english vs spanish) ------")
print(f"ED (mean pt):  t={edlos_t:.4f}, p-value={edlos_p:.4g}, n_english={len(ed_los_eng)}, n_spanish={len(ed_los_esp)}")
print(f"Admissions (mean pt): t={admlos_t:.4f}, p-value={admlos_p:.4g}, n_english={len(adm_los_eng)}, n_spanish={len(adm_los_esp)}")

if edlos_p < 0.05:
    print(">>> Statistically significant difference in mean ED stay per patient between groups.")
else:
    print(">>> NO statistically significant difference in mean ED stay per patient between groups.")

if admlos_p < 0.05:
    print(">>> Statistically significant difference in mean Admissions stay per patient between groups.")
else:
    print(">>> NO statistically significant difference in mean Admissions stay per patient between groups.")

# --- Box/whisker plots as before, for mean LOS per patient by language ---
# Reuse plot_box_with_stars

# ED LOS plot
plot_box_with_stars(
    data=ed_los_per_patient.rename(columns={'language_label': 'Language'}),
    x="Language",
    y="ed_los_days",
    pvalue=edlos_p,
    stat_label="Welch's t-test",
    filename="mean_ed_los_per_patient_boxplot.png",
    ylab="Mean Emergency Department Length of Stay",
    title="Mean Emergency Department Length of Stay: English vs Spanish",
    xtick_labels=["English", "Spanish"]
)
# Admissions LOS plot
plot_box_with_stars(
    data=adm_los_per_patient.rename(columns={'language_label': 'Language'}),
    x="Language",
    y="adm_los_days",
    pvalue=admlos_p,
    stat_label="Welch's t-test",
    filename="mean_admissions_los_per_patient_boxplot.png",
    ylab="Mean Admissions Length of Stay",
    title="Mean Admissions Length of Stay: English vs Spanish",
    xtick_labels=["English", "Spanish"]
)
