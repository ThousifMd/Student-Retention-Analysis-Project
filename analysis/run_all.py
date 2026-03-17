"""
run_all.py — Single entry point.
1. Load data
2. Compute ALL stats (single source of truth)
3. Generate image charts (histogram, heatmap, bubble)
4. Build presentation from stats
"""

import sys
import os
import time

ANALYSIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(ANALYSIS_DIR)
sys.path.insert(0, ANALYSIS_DIR)
sys.path.insert(0, os.path.join(PROJECT_DIR, 'presentation'))

start = time.time()

print("=" * 60)
print("IR ANALYST PRESENTATION - FULL PIPELINE")
print("=" * 60)

# Step 1: Load data
print("\n[1/4] Loading and cleaning data...")
from load_and_clean_module import load_and_clean
df = load_and_clean()
print(f"  Loaded {len(df)} active students")

# Step 2: Compute all stats
print("\n[2/4] Computing all statistics...")
from compute_stats import compute_all
stats = compute_all(df)

# Step 3: Generate image charts (histogram, heatmap, bubble)
print("\n[3/4] Generating image-based charts...")
from generate_charts import generate_all
generate_all(stats)

# Step 4: Build presentation
print("\n[4/4] Building presentation...")
from build_pptx import build_presentation
output_path = build_presentation(stats)

elapsed = time.time() - start
print(f"\n{'=' * 60}")
print(f"PIPELINE COMPLETE in {elapsed:.1f}s")
print(f"Output: {output_path}")
print(f"{'=' * 60}")
