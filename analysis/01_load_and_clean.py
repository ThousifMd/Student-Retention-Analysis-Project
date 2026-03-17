"""
01_load_and_clean.py
Loads the Excel file, merges all 3 tabs, creates derived columns,
and exports a clean DataFrame for downstream analysis scripts.
"""

import pandas as pd
import numpy as np
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'DataforCandidateAnalysis.xlsx')


def load_and_clean():
    # Load all 3 tabs
    matric = pd.read_excel(DATA_PATH, sheet_name='Matric2018-21')
    pell = pd.read_excel(DATA_PATH, sheet_name='Pell')
    fg = pd.read_excel(DATA_PATH, sheet_name='FG')

    # Rename long column
    matric = matric.rename(columns={'POPULATION (at original matriculation)': 'POPULATION'})

    # Merge Pell (left join — keep only students in main tab)
    matric = matric.merge(pell, on='Unique_ID', how='left')
    matric['pell_eligible'] = matric['pell_eligible'] == 'Pell Eligible'

    # Merge First-Gen (left join)
    matric = matric.merge(fg, on='Unique_ID', how='left')
    matric['first_gen'] = matric['First Gen - Student'] == 'FirstGen'

    # Graduated flag — graduation date takes priority over separation
    matric['graduated'] = matric['GRADUATION_DATE'].notna()

    # Athlete flag
    matric['is_athlete'] = matric['Sport'].notna()

    # Exclude deceased students for rate calculations
    matric['is_deceased'] = matric['DECEASED_FLAG'] == 'Y'

    # Active students (non-deceased) — used for all rate calculations
    df = matric[~matric['is_deceased']].copy()

    # Clean population labels for presentation
    df['POPULATION'] = df['POPULATION'].map({
        'FRSHMN': 'Freshman',
        'TRNSFR': 'Transfer',
        'PT': 'Part-Time'
    })

    # Clean ethnicity labels
    eth_map = {
        'White': 'White',
        'Black': 'Black',
        'Hispanic': 'Hispanic',
        'Asian': 'Asian',
        'Two or Mor': 'Two or More',
        'Amer Ind': 'American Indian',
        'Non-Res': 'Non-Resident',
        'Unknown': 'Unknown'
    }
    df['Eth_desc'] = df['Eth_desc'].map(eth_map)

    # Pell label
    df['pell_label'] = df['pell_eligible'].map({True: 'Pell Eligible', False: 'Not Pell Eligible'})

    # First-gen label
    df['firstgen_label'] = df['first_gen'].map({True: 'First-Generation', False: 'Continuing-Generation'})

    # Athlete label
    df['athlete_label'] = df['is_athlete'].map({True: 'Athlete', False: 'Non-Athlete'})

    print(f"Loaded {len(matric)} total students, {len(df)} active (non-deceased)")
    print(f"Graduated: {df['graduated'].sum()} | Not graduated: {(~df['graduated']).sum()}")
    print(f"Athletes: {df['is_athlete'].sum()} | Non-athletes: {(~df['is_athlete']).sum()}")

    return df


if __name__ == '__main__':
    df = load_and_clean()
    print(df.info())
