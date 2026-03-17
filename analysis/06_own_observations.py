"""
06_own_observations.py
Deliverable 5.5 — Candidate's Own Observations
1. Graduation rate trend by cohort year (2018-2020)
2. First-Gen + Pell intersection (doubly at-risk)
3. GPA distribution: graduates vs non-graduates (KDE)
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

sns.set_theme(style='whitegrid', font_scale=1.1)
TITLE_COLOR = '#1D3557'
GRAD_COLOR = '#2E86AB'
NOT_GRAD_COLOR = '#E84855'


def save(fig, name):
    fig.savefig(os.path.join(CHARTS_DIR, name), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {name}")


def run_observations(df):
    print("\n" + "="*60)
    print("DELIVERABLE 5.5: OWN OBSERVATIONS")
    print("="*60)

    # --- Observation 1: Graduation Rate Trend by Cohort Year ---
    print("\n--- Observation 1: Graduation Rate by Cohort Year ---")

    # Use all years but annotate 2021 caveat
    yearly = df.groupby('MC_MATRIC_YEAR').agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    yearly['grad_rate'] = (yearly['graduated'] / yearly['total'] * 100).round(1)
    print(yearly.to_string(index=False))

    fig, ax = plt.subplots(figsize=(10, 6))
    years = yearly['MC_MATRIC_YEAR'].astype(str)

    # Only show 2018-2020 in main bars, 2021 grayed out
    colors = [GRAD_COLOR, GRAD_COLOR, GRAD_COLOR, '#CCCCCC']
    bars = ax.bar(years, yearly['grad_rate'], color=colors, width=0.5)

    for bar, rate, total, grad in zip(bars, yearly['grad_rate'], yearly['total'], yearly['graduated']):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                f'{rate:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=13)
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()/2,
                f'{int(grad)}/{int(total)}', ha='center', va='center',
                fontsize=10, color='white', fontweight='bold')

    ax.set_xlabel('Matriculation Year', fontsize=12)
    ax.set_ylabel('Graduation Rate (%)', fontsize=12)
    ax.set_title('Graduation Rate by Cohort Year',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)
    ax.set_ylim(0, 65)

    # Annotate 2021
    ax.annotate('2021 cohort still\nin progress',
                xy=(3, yearly.iloc[3]['grad_rate']),
                xytext=(2.5, 30), fontsize=10, color='gray',
                arrowprops=dict(arrowstyle='->', color='gray'))

    fig.text(0.5, -0.02, 'Source: College Candidate Analysis Dataset. 2021 cohort grayed out (insufficient time to graduate).',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'obs_grad_rate_by_year.png')

    # --- Observation 2: First-Gen + Pell Intersection ---
    print("\n--- Observation 2: First-Gen + Pell Intersection ---")

    df_rate = df[df['MC_MATRIC_YEAR'] <= 2020].copy()

    df_rate['risk_group'] = 'Neither'
    df_rate.loc[df_rate['pell_eligible'] & ~df_rate['first_gen'], 'risk_group'] = 'Pell Only'
    df_rate.loc[~df_rate['pell_eligible'] & df_rate['first_gen'], 'risk_group'] = 'First-Gen Only'
    df_rate.loc[df_rate['pell_eligible'] & df_rate['first_gen'], 'risk_group'] = 'Both Pell + First-Gen'

    risk_stats = df_rate.groupby('risk_group').agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    risk_stats['grad_rate'] = (risk_stats['graduated'] / risk_stats['total'] * 100).round(1)

    # Order from highest risk to lowest
    order = ['Both Pell + First-Gen', 'Pell Only', 'First-Gen Only', 'Neither']
    risk_stats['risk_group'] = pd.Categorical(risk_stats['risk_group'], categories=order, ordered=True)
    risk_stats = risk_stats.sort_values('risk_group')

    print(risk_stats.to_string(index=False))

    fig, ax = plt.subplots(figsize=(10, 6))
    colors_risk = ['#E84855', '#F4A261', '#A8DADC', '#2E86AB']
    bars = ax.bar(risk_stats['risk_group'], risk_stats['grad_rate'],
                   color=colors_risk, width=0.5)

    for bar, rate, total, grad in zip(bars, risk_stats['grad_rate'],
                                        risk_stats['total'], risk_stats['graduated']):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                f'{rate:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=13)
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()/2,
                f'{int(grad)} of {int(total)}', ha='center', va='center',
                fontsize=10, color='white', fontweight='bold')

    ax.set_ylabel('Graduation Rate (%)', fontsize=12)
    ax.set_title('Graduation Rate by Risk Group: Pell + First-Generation Status\n(Cohorts 2018-2020)',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)
    ax.set_ylim(0, max(risk_stats['grad_rate']) + 15)
    ax.set_xticklabels(risk_stats['risk_group'], rotation=15, ha='right')

    fig.text(0.5, -0.03, 'Source: College Candidate Analysis Dataset. "Both" = Pell Eligible AND First-Generation.',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'obs_pell_firstgen_intersection.png')

    # --- Observation 3: GPA Distribution — Graduates vs Non-Graduates ---
    print("\n--- Observation 3: GPA Distribution (KDE) ---")

    # Exclude 0.0 GPA students for cleaner visualization (likely dropped immediately)
    df_gpa = df_rate[df_rate['Cumulative_GPA'] > 0].copy()

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.kdeplot(data=df_gpa[df_gpa['graduated']]['Cumulative_GPA'],
                ax=ax, color=GRAD_COLOR, fill=True, alpha=0.4, linewidth=2,
                label=f'Graduated (n={df_gpa["graduated"].sum()})')
    sns.kdeplot(data=df_gpa[~df_gpa['graduated']]['Cumulative_GPA'],
                ax=ax, color=NOT_GRAD_COLOR, fill=True, alpha=0.4, linewidth=2,
                label=f'Not Graduated (n={(~df_gpa["graduated"]).sum()})')

    ax.set_xlabel('Cumulative GPA', fontsize=12)
    ax.set_ylabel('Density', fontsize=12)
    ax.set_title('GPA Distribution: Graduates vs. Non-Graduates (Cohorts 2018-2020)',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)
    ax.legend(fontsize=11)

    # Add mean lines
    grad_mean = df_gpa[df_gpa['graduated']]['Cumulative_GPA'].mean()
    not_grad_mean = df_gpa[~df_gpa['graduated']]['Cumulative_GPA'].mean()
    ax.axvline(grad_mean, color=GRAD_COLOR, linestyle='--', linewidth=1.5)
    ax.axvline(not_grad_mean, color=NOT_GRAD_COLOR, linestyle='--', linewidth=1.5)
    ax.text(grad_mean + 0.05, ax.get_ylim()[1] * 0.9,
            f'Grad Mean: {grad_mean:.2f}', color=GRAD_COLOR, fontsize=10)
    ax.text(not_grad_mean + 0.05, ax.get_ylim()[1] * 0.8,
            f'Non-Grad Mean: {not_grad_mean:.2f}', color=NOT_GRAD_COLOR, fontsize=10)

    fig.text(0.5, -0.02, 'Students with 0.0 GPA excluded. Dashed lines indicate group means.',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'obs_gpa_kde.png')

    print("\nOwn observations complete.")


if __name__ == '__main__':
    df = load_and_clean()
    run_observations(df)
