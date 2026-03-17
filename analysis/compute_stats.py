"""
compute_stats.py
Single source of truth — computes ALL statistics used in the presentation.
Every number on every slide comes from this module.
"""

import pandas as pd
import numpy as np


def compute_all(df):
    """
    Returns a dict with every stat needed for the presentation.
    The presentation builder reads ONLY from this dict — no re-computation.
    """
    stats = {}
    n_total = len(df)
    stats['n_total'] = n_total

    # ── Overall outcomes ──
    n_grad = int(df['graduated'].sum())
    n_separated = int(((~df['graduated']) & df['Separation_date'].notna()).sum())
    n_still = int(((~df['graduated']) & df['Separation_date'].isna()).sum())
    stats['n_graduated'] = n_grad
    stats['n_separated'] = n_separated
    stats['n_still_enrolled'] = n_still
    stats['overall_grad_rate'] = round(n_grad / n_total * 100, 1)

    # ── Cohort filter: 2018-2020 for rate calculations ──
    df_rate = df[df['MC_MATRIC_YEAR'] <= 2020].copy()
    n_rate = len(df_rate)
    stats['n_rate_cohort'] = n_rate
    stats['rate_cohort_grad_rate'] = round(df_rate['graduated'].mean() * 100, 1)

    # ── Cohort breakdown (all years, for trend chart) ──
    yearly = df.groupby('MC_MATRIC_YEAR').agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    yearly['grad_rate'] = (yearly['graduated'] / yearly['total'] * 100).round(1)
    stats['yearly'] = yearly.to_dict('records')

    # ── DEMOGRAPHIC: Gender (2018-2020) ──
    stats['gender'] = _group_grad_rate(df_rate, 'gender')

    # ── DEMOGRAPHIC: Ethnicity (2018-2020) ──
    eth_order = ['White', 'Black', 'Hispanic', 'Asian', 'Two or More',
                 'American Indian', 'Non-Resident', 'Unknown']
    stats['ethnicity'] = _group_grad_rate(df_rate, 'Eth_desc', order=eth_order)

    # ── DEMOGRAPHIC: Pell (2018-2020) ──
    stats['pell'] = _group_grad_rate(df_rate, 'pell_label',
                                      order=['Pell Eligible', 'Not Pell Eligible'])

    # ── DEMOGRAPHIC: First-Gen (2018-2020) ──
    stats['firstgen'] = _group_grad_rate(df_rate, 'firstgen_label',
                                          order=['First-Generation', 'Continuing-Generation'])

    # ── DEMOGRAPHIC: Population (2018-2020) ──
    stats['population'] = _group_grad_rate(df_rate, 'POPULATION',
                                            order=['Freshman', 'Transfer', 'Part-Time'])

    # ── ATHLETE: Overall (2018-2020) ──
    stats['athlete'] = _group_grad_rate(df_rate, 'athlete_label',
                                         order=['Athlete', 'Non-Athlete'])

    # ── ATHLETE: By sport (2018-2020, min 5 students) ──
    athletes_only = df_rate[df_rate['is_athlete']].copy()
    sport_stats = athletes_only.groupby('Sport').agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    sport_stats['not_graduated'] = sport_stats['total'] - sport_stats['graduated']
    sport_stats['grad_rate'] = (sport_stats['graduated'] / sport_stats['total'] * 100).round(1)
    sport_stats = sport_stats[sport_stats['total'] >= 5].sort_values('grad_rate', ascending=False)
    stats['by_sport'] = sport_stats.to_dict('records')

    # ── GPA BY MAJOR (graduates only, min 3 students) ──
    grad_df = df[df['graduated']].copy()
    stats['n_graduates'] = len(grad_df)
    stats['overall_grad_gpa'] = round(grad_df['Cumulative_GPA'].mean(), 2)

    gpa_major = grad_df.groupby('Major1').agg(
        count=('Cumulative_GPA', 'count'),
        mean_gpa=('Cumulative_GPA', 'mean')
    ).reset_index()
    gpa_major = gpa_major[gpa_major['count'] >= 3].copy()
    gpa_major['mean_gpa'] = gpa_major['mean_gpa'].round(2)
    gpa_major = gpa_major.sort_values('mean_gpa', ascending=False)
    stats['gpa_by_major'] = gpa_major.head(20).to_dict('records')

    # ── CREDITS BY MAJOR (graduates only, min 3 students) ──
    stats['overall_grad_credits'] = round(grad_df['TOTAL_CREDITS'].mean(), 1)

    credits_major = grad_df.groupby('Major1').agg(
        count=('TOTAL_CREDITS', 'count'),
        mean_credits=('TOTAL_CREDITS', 'mean')
    ).reset_index()
    credits_major = credits_major[credits_major['count'] >= 3].copy()
    credits_major['mean_credits'] = credits_major['mean_credits'].round(1)
    credits_major = credits_major.sort_values('mean_credits', ascending=False)
    stats['credits_by_major'] = credits_major.head(20).to_dict('records')

    # ── GPA vs CREDITS scatter data (graduates, min 3) ──
    scatter = grad_df.groupby('Major1').agg(
        count=('Cumulative_GPA', 'count'),
        mean_gpa=('Cumulative_GPA', 'mean'),
        mean_credits=('TOTAL_CREDITS', 'mean')
    ).reset_index()
    scatter = scatter[scatter['count'] >= 3].copy()
    scatter['mean_gpa'] = scatter['mean_gpa'].round(2)
    scatter['mean_credits'] = scatter['mean_credits'].round(1)
    stats['gpa_vs_credits'] = scatter.to_dict('records')

    # ── OBS: Pell + First-Gen intersection (2018-2020) ──
    df_rate['risk_group'] = 'Neither'
    df_rate.loc[df_rate['pell_eligible'] & ~df_rate['first_gen'], 'risk_group'] = 'Pell Only'
    df_rate.loc[~df_rate['pell_eligible'] & df_rate['first_gen'], 'risk_group'] = 'First-Gen Only'
    df_rate.loc[df_rate['pell_eligible'] & df_rate['first_gen'], 'risk_group'] = 'Both Pell + First-Gen'

    risk_order = ['Both Pell + First-Gen', 'Pell Only', 'First-Gen Only', 'Neither']
    stats['risk_intersection'] = _group_grad_rate(df_rate, 'risk_group', order=risk_order)

    # ── OBS: GPA distribution — raw arrays for histogram ──
    grad_gpa_arr = df_rate[df_rate['graduated']]['Cumulative_GPA'].values
    not_grad_gpa_arr = df_rate[~df_rate['graduated']]['Cumulative_GPA'].values
    stats['gpa_hist'] = {
        'graduated': grad_gpa_arr.tolist(),
        'not_graduated': not_grad_gpa_arr.tolist(),
        'grad_mean': round(float(grad_gpa_arr.mean()), 2),
        'not_grad_mean': round(float(not_grad_gpa_arr.mean()), 2),
        'n_grad': len(grad_gpa_arr),
        'n_not_grad': len(not_grad_gpa_arr),
    }

    # ── OBS: GPA buckets (for text insights) ──
    bins = [0, 2.0, 2.5, 3.0, 3.5, 4.01]
    labels = ['0-2.0', '2.0-2.5', '2.5-3.0', '3.0-3.5', '3.5-4.0']
    grad_buckets = pd.cut(pd.Series(grad_gpa_arr), bins=bins, labels=labels, right=False).value_counts().sort_index()
    not_grad_buckets = pd.cut(pd.Series(not_grad_gpa_arr), bins=bins, labels=labels, right=False).value_counts().sort_index()
    stats['gpa_buckets'] = {
        'labels': labels,
        'graduated': [int(x) for x in grad_buckets.values],
        'not_graduated': [int(x) for x in not_grad_buckets.values],
    }

    # ── OBS: Heatmap — Graduation rate by Ethnicity × Gender (2018-2020) ──
    # Only include ethnicities with n >= 10 total
    eth_gender = df_rate.groupby(['Eth_desc', 'gender']).agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    eth_gender['grad_rate'] = (eth_gender['graduated'] / eth_gender['total'] * 100).round(1)

    # Pivot for heatmap
    heatmap_rate = eth_gender.pivot(index='Eth_desc', columns='gender', values='grad_rate')
    heatmap_n = eth_gender.pivot(index='Eth_desc', columns='gender', values='total')

    # Filter to ethnicities with enough data
    eth_totals = df_rate.groupby('Eth_desc')['graduated'].count()
    valid_eth = eth_totals[eth_totals >= 15].index.tolist()
    heatmap_rate = heatmap_rate.loc[heatmap_rate.index.isin(valid_eth)]
    heatmap_n = heatmap_n.loc[heatmap_n.index.isin(valid_eth)]

    # Sort by overall rate
    eth_overall = df_rate[df_rate['Eth_desc'].isin(valid_eth)].groupby('Eth_desc')['graduated'].mean()
    sort_order = eth_overall.sort_values(ascending=False).index.tolist()
    heatmap_rate = heatmap_rate.loc[sort_order]
    heatmap_n = heatmap_n.loc[sort_order]

    stats['heatmap'] = {
        'rate': heatmap_rate,   # DataFrame — kept as-is for seaborn
        'n': heatmap_n,         # DataFrame
        'ethnicities': sort_order,
        'genders': ['F', 'M'],
    }

    # ── Verification ──
    _print_verification(stats)

    return stats


def _group_grad_rate(df, col, order=None):
    grouped = df.groupby(col).agg(
        total=('graduated', 'count'),
        graduated=('graduated', 'sum')
    ).reset_index()
    grouped['not_graduated'] = grouped['total'] - grouped['graduated']
    grouped['grad_rate'] = (grouped['graduated'] / grouped['total'] * 100).round(1)
    if order:
        grouped[col] = pd.Categorical(grouped[col], categories=order, ordered=True)
        grouped = grouped.sort_values(col)
    grouped = grouped.rename(columns={col: 'group'})
    return grouped.to_dict('records')


def _print_verification(stats):
    print("\n" + "="*60)
    print("STAT VERIFICATION - These numbers appear on slides")
    print("="*60)

    print(f"\nTotal active students: {stats['n_total']}")
    print(f"Graduated: {stats['n_graduated']} ({stats['overall_grad_rate']}%)")
    print(f"Separated: {stats['n_separated']}")
    print(f"Still enrolled: {stats['n_still_enrolled']}")
    print(f"Rate cohort (2018-2020): n={stats['n_rate_cohort']}, grad rate={stats['rate_cohort_grad_rate']}%")

    print("\n--- Yearly ---")
    for y in stats['yearly']:
        print(f"  {y['MC_MATRIC_YEAR']}: {y['graduated']}/{y['total']} = {y['grad_rate']}%")

    print("\n--- Gender (2018-2020) ---")
    for g in stats['gender']:
        print(f"  {g['group']}: {g['graduated']}/{g['total']} = {g['grad_rate']}%")

    print("\n--- Ethnicity (2018-2020) ---")
    for e in stats['ethnicity']:
        print(f"  {e['group']}: {e['graduated']}/{e['total']} = {e['grad_rate']}%")

    print("\n--- Pell (2018-2020) ---")
    for p in stats['pell']:
        print(f"  {p['group']}: {p['graduated']}/{p['total']} = {p['grad_rate']}%")

    print("\n--- First-Gen (2018-2020) ---")
    for f in stats['firstgen']:
        print(f"  {f['group']}: {f['graduated']}/{f['total']} = {f['grad_rate']}%")

    print("\n--- Athlete (2018-2020) ---")
    for a in stats['athlete']:
        print(f"  {a['group']}: {a['graduated']}/{a['total']} = {a['grad_rate']}%")

    print("\n--- Risk Intersection (2018-2020) ---")
    for r in stats['risk_intersection']:
        print(f"  {r['group']}: {r['graduated']}/{r['total']} = {r['grad_rate']}%")

    print("\n--- GPA Histogram ---")
    print(f"  Grad mean GPA: {stats['gpa_hist']['grad_mean']}, n={stats['gpa_hist']['n_grad']}")
    print(f"  Not-grad mean GPA: {stats['gpa_hist']['not_grad_mean']}, n={stats['gpa_hist']['n_not_grad']}")

    print("\n--- Heatmap (Ethnicity x Gender) ---")
    print(stats['heatmap']['rate'].to_string())

    print("\n--- Graduates ---")
    print(f"  Total: {stats['n_graduates']}, GPA: {stats['overall_grad_gpa']}, Credits: {stats['overall_grad_credits']}")

    print("\n" + "="*60)
