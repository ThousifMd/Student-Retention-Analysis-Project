"""
05_credits_by_major.py
Deliverable 5.4 — Average Credit Hours by Major (Graduates Only)
+ Bonus: GPA vs Credits scatter plot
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
PRIMARY_COLOR = '#1D3557'
TITLE_COLOR = '#1D3557'


def save(fig, name):
    fig.savefig(os.path.join(CHARTS_DIR, name), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {name}")


def run_credits_analysis(df):
    print("\n" + "="*60)
    print("DELIVERABLE 5.4: AVG CREDIT HOURS BY MAJOR (GRADUATES)")
    print("="*60)

    grad_df = df[df['graduated']].copy()
    print(f"\nTotal graduates: {len(grad_df)}")

    # Credits by major — exclude majors with < 3 graduates
    credit_stats = grad_df.groupby('Major1').agg(
        count=('TOTAL_CREDITS', 'count'),
        mean_credits=('TOTAL_CREDITS', 'mean'),
        std_credits=('TOTAL_CREDITS', 'std'),
        median_credits=('TOTAL_CREDITS', 'median')
    ).reset_index()

    credit_stats = credit_stats[credit_stats['count'] >= 3].copy()
    credit_stats['mean_credits'] = credit_stats['mean_credits'].round(1)
    credit_stats = credit_stats.sort_values('mean_credits', ascending=False)

    print(f"\nMajors with 3+ graduates: {len(credit_stats)}")
    print("\nAverage Credit Hours by Major (Top 20):")
    print(credit_stats.head(20).to_string(index=False))

    # Top 20 chart
    top20 = credit_stats.head(20).sort_values('mean_credits', ascending=True)

    fig, ax = plt.subplots(figsize=(10, 8))
    colors = plt.cm.YlOrRd(np.linspace(0.2, 0.8, len(top20)))
    bars = ax.barh(top20['Major1'], top20['mean_credits'], color=colors)

    for i, (credits, count) in enumerate(zip(top20['mean_credits'], top20['count'])):
        ax.text(credits + 1, i, f'{credits:.1f} (n={int(count)})',
                va='center', fontsize=10)

    ax.set_xlabel('Average Credit Hours', fontsize=12)
    ax.set_title('Average Credit Hours by Major — Graduates Only (min. 3 students)',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)

    # 120 credit reference line (standard bachelor's)
    ax.axvline(x=120, color='#2E86AB', linestyle='--', linewidth=2,
               label='120 Credits (Standard)')
    overall_credits = grad_df['TOTAL_CREDITS'].mean()
    ax.axvline(x=overall_credits, color='#E84855', linestyle='--', linewidth=2,
               label=f'Overall Avg ({overall_credits:.1f})')
    ax.legend(loc='lower right', fontsize=10)

    fig.text(0.5, -0.01, f'Source: College Candidate Analysis Dataset, graduates only (n={len(grad_df)})',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'credits_by_major.png')

    # --- Bonus: GPA vs Credits Scatter by Major ---
    major_stats = grad_df.groupby('Major1').agg(
        count=('Cumulative_GPA', 'count'),
        mean_gpa=('Cumulative_GPA', 'mean'),
        mean_credits=('TOTAL_CREDITS', 'mean')
    ).reset_index()
    major_stats = major_stats[major_stats['count'] >= 3].copy()

    fig, ax = plt.subplots(figsize=(10, 8))
    scatter = ax.scatter(major_stats['mean_credits'], major_stats['mean_gpa'],
                          s=major_stats['count'] * 15, alpha=0.7,
                          c=major_stats['mean_gpa'], cmap='RdYlGn',
                          edgecolors='gray', linewidth=0.5)

    # Label top majors (by count)
    top_majors = major_stats.nlargest(12, 'count')
    for _, row in top_majors.iterrows():
        ax.annotate(row['Major1'],
                     (row['mean_credits'], row['mean_gpa']),
                     textcoords="offset points", xytext=(8, 5),
                     fontsize=9, color='#1D3557')

    ax.set_xlabel('Average Credit Hours', fontsize=12)
    ax.set_ylabel('Average GPA', fontsize=12)
    ax.set_title('GPA vs. Credit Hours by Major (Graduates Only)',
                 fontsize=14, fontweight='bold', color=TITLE_COLOR)

    # Add colorbar
    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label('Average GPA', fontsize=10)

    fig.text(0.5, -0.01, 'Bubble size = number of graduates in major. Min. 3 students per major.',
             ha='center', fontsize=9, style='italic', color='gray')
    plt.tight_layout()
    save(fig, 'gpa_vs_credits_scatter.png')

    print("\nCredits analysis complete.")


if __name__ == '__main__':
    df = load_and_clean()
    run_credits_analysis(df)
