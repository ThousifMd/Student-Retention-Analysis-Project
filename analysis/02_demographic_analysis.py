"""
02_demographic_analysis.py
Deliverable 5.1 — Demographic profiles: Graduates vs. Non-Graduates
Breakdowns: Gender, Ethnicity, Pell, First-Gen, Population
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from load_and_clean_module import load_and_clean

CHARTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'charts')
os.makedirs(CHARTS_DIR, exist_ok=True)

# Style
sns.set_theme(style='whitegrid', font_scale=1.1)
GRAD_COLOR = '#2E86AB'
NOT_GRAD_COLOR = '#E84855'
TITLE_COLOR = '#1D3557'


def save(fig, name):
    fig.savefig(os.path.join(CHARTS_DIR, name), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {name}")


def grad_rate_chart(df, group_col, title, filename, order=None, figsize=(10, 6)):
    """Creates a grouped bar chart showing graduation rate by category."""
    stats = df.groupby(group_col).agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    stats['not_graduated'] = stats['total'] - stats['graduated']
    stats['grad_rate'] = (stats['graduated'] / stats['total'] * 100).round(1)

    if order:
        stats[group_col] = pd.Categorical(stats[group_col], categories=order, ordered=True)
        stats = stats.sort_values(group_col)

    fig, ax1 = plt.subplots(figsize=figsize)

    x = np.arange(len(stats))
    width = 0.35

    bars1 = ax1.bar(x - width/2, stats['graduated'], width,
                     label='Graduated', color=GRAD_COLOR)
    bars2 = ax1.bar(x + width/2, stats['not_graduated'], width,
                     label='Not Graduated', color=NOT_GRAD_COLOR)

    ax1.set_xlabel(group_col if group_col != 'Eth_desc' else 'Ethnicity', fontsize=12)
    ax1.set_ylabel('Number of Students', fontsize=12)
    ax1.set_title(title, fontsize=14, fontweight='bold', color=TITLE_COLOR)
    ax1.set_xticks(x)
    ax1.set_xticklabels(stats[group_col], rotation=30 if len(stats) > 4 else 0, ha='right' if len(stats) > 4 else 'center')
    ax1.legend()

    # Add graduation rate labels on top of graduated bars
    for i, (bar, rate, total) in enumerate(zip(bars1, stats['grad_rate'], stats['total'])):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                 f'{rate:.1f}%', ha='center', va='bottom', fontweight='bold',
                 fontsize=10, color=GRAD_COLOR)

    # Add count labels
    for bar in bars1:
        h = bar.get_height()
        if h > 0:
            ax1.text(bar.get_x() + bar.get_width()/2, h/2,
                     str(int(h)), ha='center', va='center', fontsize=9, color='white', fontweight='bold')
    for bar in bars2:
        h = bar.get_height()
        if h > 0:
            ax1.text(bar.get_x() + bar.get_width()/2, h/2,
                     str(int(h)), ha='center', va='center', fontsize=9, color='white', fontweight='bold')

    # Source note
    fig.text(0.5, -0.02, f'Source: College Candidate Analysis Dataset, n={stats["total"].sum()}',
             ha='center', fontsize=9, style='italic', color='gray')

    plt.tight_layout()
    save(fig, filename)

    return stats


def grad_rate_summary_table(df, group_col, label):
    """Returns a summary table for printing."""
    stats = df.groupby(group_col).agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    stats['grad_rate'] = (stats['graduated'] / stats['total'] * 100).round(1)
    print(f"\n  {label}:")
    print(stats.to_string(index=False))
    return stats


def run_demographic_analysis(df):
    print("\n" + "="*60)
    print("DELIVERABLE 5.1: DEMOGRAPHIC PROFILES")
    print("="*60)

    # Exclude 2021 cohort for graduation rate (too recent)
    df_rate = df[df['MC_MATRIC_YEAR'] <= 2020].copy()
    print(f"\nUsing cohorts 2018-2020 for graduation rates (n={len(df_rate)})")
    print(f"Overall graduation rate: {df_rate['graduated'].mean()*100:.1f}%")

    # 1. Gender
    print("\n--- Gender ---")
    grad_rate_summary_table(df_rate, 'gender', 'Gender')
    grad_rate_chart(df_rate, 'gender',
                    'Graduation Rate by Gender (Cohorts 2018-2020)',
                    'demographic_gender.png',
                    order=['F', 'M'],
                    figsize=(8, 6))

    # 2. Ethnicity
    print("\n--- Ethnicity ---")
    eth_order = ['White', 'Black', 'Hispanic', 'Asian', 'Two or More',
                 'American Indian', 'Non-Resident', 'Unknown']
    grad_rate_summary_table(df_rate, 'Eth_desc', 'Ethnicity')
    grad_rate_chart(df_rate, 'Eth_desc',
                    'Graduation Rate by Ethnicity (Cohorts 2018-2020)',
                    'demographic_ethnicity.png',
                    order=eth_order,
                    figsize=(12, 6))

    # 3. Pell Status
    print("\n--- Pell Status ---")
    grad_rate_summary_table(df_rate, 'pell_label', 'Pell Status')
    grad_rate_chart(df_rate, 'pell_label',
                    'Graduation Rate by Pell Eligibility (Cohorts 2018-2020)',
                    'demographic_pell.png',
                    order=['Pell Eligible', 'Not Pell Eligible'],
                    figsize=(8, 6))

    # 4. First-Gen Status
    print("\n--- First-Generation Status ---")
    grad_rate_summary_table(df_rate, 'firstgen_label', 'First-Gen Status')
    grad_rate_chart(df_rate, 'firstgen_label',
                    'Graduation Rate by First-Generation Status (Cohorts 2018-2020)',
                    'demographic_firstgen.png',
                    order=['First-Generation', 'Continuing-Generation'],
                    figsize=(8, 6))

    # 5. Population Type (note: very skewed, mostly freshmen)
    print("\n--- Population Type ---")
    grad_rate_summary_table(df_rate, 'POPULATION', 'Population Type')
    grad_rate_chart(df_rate, 'POPULATION',
                    'Graduation Rate by Population Type (Cohorts 2018-2020)',
                    'demographic_population.png',
                    order=['Freshman', 'Transfer', 'Part-Time'],
                    figsize=(8, 6))

    print("\nDemographic analysis complete.")


if __name__ == '__main__':
    df = load_and_clean()
    run_demographic_analysis(df)
