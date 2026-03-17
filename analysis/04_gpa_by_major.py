"""
04_gpa_by_major.py
Deliverable 5.3 — Average GPA by Major (Graduates Only)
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
PRIMARY_COLOR = '#2E86AB'
TITLE_COLOR = '#1D3557'


def save(fig, name):
    fig.savefig(os.path.join(CHARTS_DIR, name), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {name}")


def run_gpa_analysis(df):
    print("\n" + "="*60)
    print("DELIVERABLE 5.3: AVERAGE GPA BY MAJOR (GRADUATES)")
    print("="*60)

    # Filter to graduates only
    grad_df = df[df['graduated']].copy()
    print(f"\nTotal graduates: {len(grad_df)}")

    # GPA by major — exclude majors with < 3 graduates
    gpa_stats = grad_df.groupby('Major1').agg(
        count=('Cumulative_GPA', 'count'),
        mean_gpa=('Cumulative_GPA', 'mean'),
        std_gpa=('Cumulative_GPA', 'std'),
        median_gpa=('Cumulative_GPA', 'median')
    ).reset_index()

    gpa_stats = gpa_stats[gpa_stats['count'] >= 3].copy()
    gpa_stats['mean_gpa'] = gpa_stats['mean_gpa'].round(2)
    gpa_stats = gpa_stats.sort_values('mean_gpa', ascending=False)

    print(f"\nMajors with 3+ graduates: {len(gpa_stats)}")
    print("\nAverage GPA by Major (Top 20):")
    print(gpa_stats.head(20).to_string(index=False))

    # Top 20 chart
    top20 = gpa_stats.head(20).sort_values('mean_gpa', ascending=True)

    fig, ax = plt.subplots(figsize=(10, 8))

    # Color gradient based on GPA
    colors = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(top20)))
    bars = ax.barh(top20['Major1'], top20['mean_gpa'], color=colors)

    for i, (gpa, count) in enumerate(zip(top20['mean_gpa'], top20['count'])):
        ax.text(gpa + 0.02, i, f'{gpa:.2f} (n={int(count)})',
                va='center', fontsize=10)

    ax.set_xlabel('Average Cumulative GPA', fontsize=12)
    ax.set_title('Average GPA by Major — Graduates Only (min. 3 students)',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)
    ax.set_xlim(0, 4.2)

    # Overall average line
    overall_gpa = grad_df['Cumulative_GPA'].mean()
    ax.axvline(x=overall_gpa, color='#E84855', linestyle='--', linewidth=2,
               label=f'Overall Avg ({overall_gpa:.2f})')
    ax.legend(loc='lower right', fontsize=10)

    fig.text(0.5, -0.01, f'Source: College Candidate Analysis Dataset, graduates only (n={len(grad_df)})',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'gpa_by_major.png')

    print("\nGPA analysis complete.")
    return gpa_stats


if __name__ == '__main__':
    df = load_and_clean()
    run_gpa_analysis(df)
