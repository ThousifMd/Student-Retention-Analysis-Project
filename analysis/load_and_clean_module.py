"""
Shared data loading module — single source of truth for all scripts.
"""

import pandas as pd
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'DataforCandidateAnalysis.xlsx')


def load_and_clean():
    matric = pd.read_excel(DATA_PATH, sheet_name='Matric2018-21')
    pell = pd.read_excel(DATA_PATH, sheet_name='Pell')
    fg = pd.read_excel(DATA_PATH, sheet_name='FG')

    matric = matric.rename(columns={'POPULATION (at original matriculation)': 'POPULATION'})

    # Left-join Pell and First-Gen
    matric = matric.merge(pell, on='Unique_ID', how='left')
    matric['pell_eligible'] = matric['pell_eligible'] == 'Pell Eligible'

    matric = matric.merge(fg, on='Unique_ID', how='left')
    matric['first_gen'] = matric['First Gen - Student'] == 'FirstGen'

    # Derived flags
    matric['graduated'] = matric['GRADUATION_DATE'].notna()
    matric['is_athlete'] = matric['Sport'].notna()
    matric['is_deceased'] = matric['DECEASED_FLAG'] == 'Y'

    # Exclude deceased
    df = matric[~matric['is_deceased']].copy()

    # Clean labels
    df['POPULATION'] = df['POPULATION'].map({
        'FRSHMN': 'Freshman', 'TRNSFR': 'Transfer', 'PT': 'Part-Time'
    })
    df['Eth_desc'] = df['Eth_desc'].map({
        'White': 'White', 'Black': 'Black', 'Hispanic': 'Hispanic',
        'Asian': 'Asian', 'Two or Mor': 'Two or More',
        'Amer Ind': 'American Indian', 'Non-Res': 'Non-Resident',
        'Unknown': 'Unknown'
    })
    df['pell_label'] = df['pell_eligible'].map({True: 'Pell Eligible', False: 'Not Pell Eligible'})
    df['firstgen_label'] = df['first_gen'].map({True: 'First-Generation', False: 'Continuing-Generation'})
    df['athlete_label'] = df['is_athlete'].map({True: 'Athlete', False: 'Non-Athlete'})

    return df
