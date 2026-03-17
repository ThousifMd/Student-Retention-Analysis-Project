"""
00_eda.py
Exploratory Data Analysis — understand distributions, relationships, and quirks
before building deliverable charts.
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

CHARTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'charts', 'eda')
os.makedirs(CHARTS_DIR, exist_ok=True)

# Style
sns.set_theme(style='whitegrid', font_scale=1.1)
PALETTE_GRAD = ['#2E86AB', '#E84855']  # Blue = graduated, Red = not


def save(fig, name):
    fig.savefig(os.path.join(CHARTS_DIR, name), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {name}")


def run_eda(df):
    print("\n" + "="*60)
    print("EXPLORATORY DATA ANALYSIS")
    print("="*60)

    # --- 1. Overall outcome distribution ---
    print("\n1. Overall Outcome Distribution")
    outcomes = pd.Series({
        'Graduated': df['graduated'].sum(),
        'Separated': df['Separation_date'].notna().sum() & ~df['graduated'],
        'Neither (Still Enrolled?)': ((~df['graduated']) & df['Separation_date'].isna()).sum()
    })
    # Recalculate properly
    graduated = df['graduated'].sum()
    separated_only = ((~df['graduated']) & df['Separation_date'].notna()).sum()
    neither = ((~df['graduated']) & df['Separation_date'].isna()).sum()
    total = len(df)
    print(f"  Graduated:    {graduated} ({graduated/total*100:.1f}%)")
    print(f"  Separated:    {separated_only} ({separated_only/total*100:.1f}%)")
    print(f"  Still Enrolled/Neither: {neither} ({neither/total*100:.1f}%)")
    print(f"  Total active: {total}")

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(['Graduated', 'Separated', 'Still Enrolled'],
                  [graduated, separated_only, neither],
                  color=['#2E86AB', '#E84855', '#F4A261'])
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 5,
                f'{h}\n({h/total*100:.1f}%)', ha='center', va='bottom', fontweight='bold')
    ax.set_title('Student Outcome Distribution (n={})'.format(total), fontsize=14, fontweight='bold')
    ax.set_ylabel('Number of Students')
    save(fig, 'eda_01_outcome_distribution.png')

    # --- 2. Cohort sizes by year ---
    print("\n2. Cohort Sizes by Matriculation Year")
    cohort = df.groupby('MC_MATRIC_YEAR').agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    )
    cohort['grad_rate'] = (cohort['graduated'] / cohort['total'] * 100).round(1)
    print(cohort)

    fig, ax1 = plt.subplots(figsize=(8, 5))
    x = cohort.index.astype(str)
    bars = ax1.bar(x, cohort['total'], color='#A8DADC', label='Total Students')
    ax1.bar(x, cohort['graduated'], color='#2E86AB', label='Graduated')
    ax1.set_ylabel('Number of Students')
    ax1.set_xlabel('Matriculation Year')
    ax1.set_title('Cohort Size and Graduation by Year', fontsize=14, fontweight='bold')
    ax2 = ax1.twinx()
    ax2.plot(x, cohort['grad_rate'], color='#E84855', marker='o', linewidth=2, label='Grad Rate %')
    ax2.set_ylabel('Graduation Rate (%)')
    ax1.legend(loc='upper left')
    ax2.legend(loc='upper right')
    save(fig, 'eda_02_cohort_by_year.png')

    # --- 3. Gender distribution ---
    print("\n3. Gender Distribution")
    gender = df['gender'].value_counts()
    print(gender)

    fig, ax = plt.subplots(figsize=(6, 5))
    gender.plot.pie(ax=ax, autopct='%1.1f%%', colors=['#2E86AB', '#F4A261'], startangle=90)
    ax.set_ylabel('')
    ax.set_title('Gender Distribution', fontsize=14, fontweight='bold')
    save(fig, 'eda_03_gender.png')

    # --- 4. Ethnicity distribution ---
    print("\n4. Ethnicity Distribution")
    eth = df['Eth_desc'].value_counts()
    print(eth)

    fig, ax = plt.subplots(figsize=(10, 5))
    eth.plot.barh(ax=ax, color='#2E86AB')
    ax.set_xlabel('Number of Students')
    ax.set_title('Students by Ethnicity', fontsize=14, fontweight='bold')
    for i, v in enumerate(eth.values):
        ax.text(v + 2, i, f'{v} ({v/total*100:.1f}%)', va='center')
    ax.invert_yaxis()
    save(fig, 'eda_04_ethnicity.png')

    # --- 5. Population type ---
    print("\n5. Population Type")
    pop = df['POPULATION'].value_counts()
    print(pop)

    fig, ax = plt.subplots(figsize=(7, 5))
    pop.plot.bar(ax=ax, color=['#2E86AB', '#3BB273', '#F4A261'])
    ax.set_ylabel('Number of Students')
    ax.set_title('Students by Population Type', fontsize=14, fontweight='bold')
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    for bar in ax.patches:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 3, str(int(h)), ha='center', fontweight='bold')
    save(fig, 'eda_05_population.png')

    # --- 6. GPA distribution ---
    print("\n6. GPA Distribution")
    print(df['Cumulative_GPA'].describe())

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(df[df['graduated']]['Cumulative_GPA'], bins=30, alpha=0.7, color='#2E86AB', label='Graduated')
    ax.hist(df[~df['graduated']]['Cumulative_GPA'], bins=30, alpha=0.7, color='#E84855', label='Not Graduated')
    ax.set_xlabel('Cumulative GPA')
    ax.set_ylabel('Number of Students')
    ax.set_title('GPA Distribution: Graduated vs. Not Graduated', fontsize=14, fontweight='bold')
    ax.legend()
    save(fig, 'eda_06_gpa_distribution.png')

    # --- 7. Credits distribution ---
    print("\n7. Credit Hours Distribution")
    print(df['TOTAL_CREDITS'].describe())

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(df[df['graduated']]['TOTAL_CREDITS'], bins=30, alpha=0.7, color='#2E86AB', label='Graduated')
    ax.hist(df[~df['graduated']]['TOTAL_CREDITS'], bins=30, alpha=0.7, color='#E84855', label='Not Graduated')
    ax.set_xlabel('Total Credit Hours')
    ax.set_ylabel('Number of Students')
    ax.set_title('Credit Hours Distribution: Graduated vs. Not Graduated', fontsize=14, fontweight='bold')
    ax.legend()
    save(fig, 'eda_07_credits_distribution.png')

    # --- 8. Pell & First-Gen overview ---
    print("\n8. Pell Eligibility")
    pell = df['pell_label'].value_counts()
    print(pell)

    print("\n9. First-Generation Status")
    fgen = df['firstgen_label'].value_counts()
    print(fgen)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    pell.plot.pie(ax=ax1, autopct='%1.1f%%', colors=['#A8DADC', '#2E86AB'], startangle=90)
    ax1.set_ylabel('')
    ax1.set_title('Pell Eligibility', fontsize=14, fontweight='bold')
    fgen.plot.pie(ax=ax2, autopct='%1.1f%%', colors=['#A8DADC', '#3BB273'], startangle=90)
    ax2.set_ylabel('')
    ax2.set_title('First-Generation Status', fontsize=14, fontweight='bold')
    save(fig, 'eda_08_pell_firstgen.png')

    # --- 9. Athletes overview ---
    print("\n10. Athlete Status")
    ath = df['athlete_label'].value_counts()
    print(ath)
    print(f"\nSports breakdown:")
    sports = df[df['is_athlete']]['Sport'].value_counts()
    print(sports)

    fig, ax = plt.subplots(figsize=(10, 6))
    sports.plot.barh(ax=ax, color='#3BB273')
    ax.set_xlabel('Number of Students')
    ax.set_title('Athletes by Sport', fontsize=14, fontweight='bold')
    for i, v in enumerate(sports.values):
        ax.text(v + 0.5, i, str(v), va='center')
    ax.invert_yaxis()
    save(fig, 'eda_09_athletes_by_sport.png')

    # --- 10. Top majors ---
    print("\n11. Top 15 Majors")
    majors = df['Major1'].value_counts().head(15)
    print(majors)

    fig, ax = plt.subplots(figsize=(10, 6))
    majors.plot.barh(ax=ax, color='#1D3557')
    ax.set_xlabel('Number of Students')
    ax.set_title('Top 15 Majors by Enrollment', fontsize=14, fontweight='bold')
    for i, v in enumerate(majors.values):
        ax.text(v + 0.5, i, str(v), va='center')
    ax.invert_yaxis()
    save(fig, 'eda_10_top_majors.png')

    # --- 11. Degree types ---
    print("\n12. Degree Types")
    deg = df['Maj1_degree'].value_counts(dropna=False)
    print(deg)

    # --- 12. Data quality summary ---
    print("\n" + "="*60)
    print("DATA QUALITY SUMMARY")
    print("="*60)
    print(f"Total records (active): {total}")
    print(f"Null Maj1_degree: {df['Maj1_degree'].isna().sum()}")
    print(f"Students with both grad + separation date: {((df['GRADUATION_DATE'].notna()) & (df['Separation_date'].notna())).sum()}")
    print(f"Students with 0.0 GPA: {(df['Cumulative_GPA'] == 0).sum()}")
    print(f"Students with 0 credits: {(df['TOTAL_CREDITS'] == 0).sum()}")
    print(f"Pell data missing: {df['pell_label'].isna().sum()}")
    print(f"First-gen data missing: {df['firstgen_label'].isna().sum()}")

    print(f"\nEDA complete. Charts saved to {CHARTS_DIR}")


if __name__ == '__main__':
    df = load_and_clean()
    run_eda(df)
