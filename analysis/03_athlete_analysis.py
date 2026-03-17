"""
03_athlete_analysis.py
Deliverable 5.2 — Graduation rates: Athletes vs. Non-Athletes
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
ATHLETE_COLOR = '#3BB273'
NON_ATHLETE_COLOR = '#A8DADC'
TITLE_COLOR = '#1D3557'


def save(fig, name):
    fig.savefig(os.path.join(CHARTS_DIR, name), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {name}")


def run_athlete_analysis(df):
    print("\n" + "="*60)
    print("DELIVERABLE 5.2: ATHLETE vs NON-ATHLETE GRADUATION RATES")
    print("="*60)

    # Exclude 2021 cohort
    df_rate = df[df['MC_MATRIC_YEAR'] <= 2020].copy()
    print(f"\nUsing cohorts 2018-2020 (n={len(df_rate)})")

    # --- 1. Overall Athlete vs Non-Athlete ---
    stats = df_rate.groupby('athlete_label').agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    stats['not_graduated'] = stats['total'] - stats['graduated']
    stats['grad_rate'] = (stats['graduated'] / stats['total'] * 100).round(1)

    print("\nAthlete vs Non-Athlete:")
    print(stats.to_string(index=False))

    fig, ax = plt.subplots(figsize=(8, 6))
    x = np.arange(len(stats))
    colors = [ATHLETE_COLOR if label == 'Athlete' else NON_ATHLETE_COLOR
              for label in stats['athlete_label']]

    bars = ax.bar(stats['athlete_label'], stats['grad_rate'], color=colors, width=0.5)

    for bar, rate, total, grad in zip(bars, stats['grad_rate'], stats['total'], stats['graduated']):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f'{rate:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=14)
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()/2,
                f'{int(grad)} of {int(total)}', ha='center', va='center',
                fontsize=11, color='white', fontweight='bold')

    ax.set_ylabel('Graduation Rate (%)', fontsize=12)
    ax.set_title('Graduation Rate: Athletes vs. Non-Athletes (Cohorts 2018-2020)',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)
    ax.set_ylim(0, max(stats['grad_rate']) + 15)
    fig.text(0.5, -0.02, f'Source: College Candidate Analysis Dataset, n={stats["total"].sum()}',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'athlete_grad_rate.png')

    # --- 2. Graduation Rate by Sport ---
    athletes = df_rate[df_rate['is_athlete']].copy()
    sport_stats = athletes.groupby('Sport').agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    sport_stats['grad_rate'] = (sport_stats['graduated'] / sport_stats['total'] * 100).round(1)
    sport_stats = sport_stats.sort_values('grad_rate', ascending=True)

    # Filter to sports with at least 5 students for meaningful rates
    sport_stats_filtered = sport_stats[sport_stats['total'] >= 5].copy()

    print("\nGraduation Rate by Sport (min 5 students):")
    print(sport_stats_filtered.sort_values('grad_rate', ascending=False).to_string(index=False))

    fig, ax = plt.subplots(figsize=(10, 8))
    bars = ax.barh(sport_stats_filtered['Sport'], sport_stats_filtered['grad_rate'],
                    color=ATHLETE_COLOR)

    for i, (rate, total) in enumerate(zip(sport_stats_filtered['grad_rate'],
                                           sport_stats_filtered['total'])):
        ax.text(rate + 1, i, f'{rate:.1f}% (n={int(total)})',
                va='center', fontsize=10)

    ax.set_xlabel('Graduation Rate (%)', fontsize=12)
    ax.set_title('Graduation Rate by Sport (Cohorts 2018-2020, min. 5 students)',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)
    ax.set_xlim(0, 100)

    # Add overall non-athlete rate as reference line
    non_athlete_rate = stats[stats['athlete_label'] == 'Non-Athlete']['grad_rate'].values[0]
    ax.axvline(x=non_athlete_rate, color='#E84855', linestyle='--', linewidth=2,
               label=f'Non-Athlete Rate ({non_athlete_rate:.1f}%)')
    ax.legend(loc='lower right', fontsize=10)

    fig.text(0.5, -0.01, 'Source: College Candidate Analysis Dataset',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'athlete_by_sport.png')

    print("\nAthlete analysis complete.")


if __name__ == '__main__':
    df = load_and_clean()
    run_athlete_analysis(df)
