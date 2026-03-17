"""
generate_charts.py
Generates matplotlib/seaborn chart images for complex visualizations
that python-pptx cannot render natively (histogram, heatmap).
All data comes from the stats dict — no re-computation.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

CHARTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'charts')
os.makedirs(CHARTS_DIR, exist_ok=True)

# Style
NAVY = '#1D3557'
BLUE = '#2E86AB'
RED = '#E84855'
TEAL = '#A8DADC'
GREEN = '#3BB273'
ORANGE = '#F4A261'


def generate_all(stats):
    print("\nGenerating image-based charts...")
    _gpa_histogram(stats)
    _heatmap(stats)
    _gpa_vs_credits_bubble(stats)
    print("  All image charts generated.")


def _gpa_histogram(stats):
    """Overlapping histogram of GPA: graduated vs not graduated."""
    fig, ax = plt.subplots(figsize=(11, 5.5))

    grad_vals = stats['gpa_hist']['graduated']
    not_grad_vals = stats['gpa_hist']['not_graduated']
    grad_mean = stats['gpa_hist']['grad_mean']
    not_grad_mean = stats['gpa_hist']['not_grad_mean']
    n_grad = stats['gpa_hist']['n_grad']
    n_not_grad = stats['gpa_hist']['n_not_grad']

    bins = np.arange(0, 4.2, 0.25)

    ax.hist(grad_vals, bins=bins, alpha=0.75, color=BLUE, edgecolor='white',
            linewidth=0.8, label=f'Graduated (n={n_grad})')
    ax.hist(not_grad_vals, bins=bins, alpha=0.65, color=RED, edgecolor='white',
            linewidth=0.8, label=f'Not Graduated (n={n_not_grad})')

    # Mean lines
    ax.axvline(grad_mean, color=BLUE, linestyle='--', linewidth=2, alpha=0.9)
    ax.axvline(not_grad_mean, color=RED, linestyle='--', linewidth=2, alpha=0.9)

    # Mean labels
    ymax = ax.get_ylim()[1]
    ax.text(grad_mean + 0.05, ymax * 0.92, f'Grad Mean\n{grad_mean}',
            color=BLUE, fontsize=10, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=BLUE, alpha=0.8))
    ax.text(not_grad_mean + 0.05, ymax * 0.75, f'Non-Grad Mean\n{not_grad_mean}',
            color=RED, fontsize=10, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=RED, alpha=0.8))

    # Highlight the 0-2.0 zone
    ax.axvspan(0, 2.0, alpha=0.08, color=RED)
    ax.text(0.9, ymax * 0.55, 'Zero graduates\nbelow 2.0 GPA',
            ha='center', fontsize=10, color=RED, fontweight='bold', style='italic')

    ax.set_xlabel('Cumulative GPA', fontsize=12, color=NAVY)
    ax.set_ylabel('Number of Students', fontsize=12, color=NAVY)
    ax.set_title('GPA Distribution: Graduates vs. Non-Graduates (Cohorts 2018-2020)',
                 fontsize=14, fontweight='bold', color=NAVY, pad=12)
    ax.legend(fontsize=11, loc='upper left', framealpha=0.9)
    ax.set_xlim(0, 4.1)

    sns.despine(ax=ax)
    fig.text(0.5, -0.01, f'Source: College Candidate Analysis Dataset, cohorts 2018-2020',
             ha='center', fontsize=9, style='italic', color='gray')

    plt.tight_layout()
    fig.savefig(os.path.join(CHARTS_DIR, 'gpa_histogram.png'), dpi=180, bbox_inches='tight')
    plt.close(fig)
    print("  Saved: gpa_histogram.png")


def _heatmap(stats):
    """Heatmap of graduation rate by Ethnicity x Gender."""
    rate_df = stats['heatmap']['rate']
    n_df = stats['heatmap']['n']

    fig, ax = plt.subplots(figsize=(8, 5.5))

    # Annotation: "rate%\n(n=count)"
    annot_data = rate_df.copy().astype(str)
    for eth in rate_df.index:
        for gen in rate_df.columns:
            r = rate_df.loc[eth, gen]
            n = n_df.loc[eth, gen]
            if np.isnan(r):
                annot_data.loc[eth, gen] = 'N/A'
            else:
                annot_data.loc[eth, gen] = f'{r:.1f}%\n(n={int(n)})'

    # Rename columns for readability
    rate_display = rate_df.rename(columns={'F': 'Female', 'M': 'Male'})
    annot_display = annot_data.rename(columns={'F': 'Female', 'M': 'Male'})

    sns.heatmap(rate_display, annot=annot_display, fmt='',
                cmap='RdYlGn', center=45, vmin=15, vmax=75,
                linewidths=2, linecolor='white',
                annot_kws={'fontsize': 12, 'fontweight': 'bold'},
                cbar_kws={'label': 'Graduation Rate (%)', 'shrink': 0.8},
                ax=ax)

    ax.set_title('Graduation Rate: Ethnicity x Gender (Cohorts 2018-2020)',
                 fontsize=14, fontweight='bold', color=NAVY, pad=12)
    ax.set_xlabel('', fontsize=12)
    ax.set_ylabel('', fontsize=12)
    ax.tick_params(axis='both', labelsize=11)

    fig.text(0.5, -0.01, 'Ethnicities with <15 total students excluded. Color scale: red = low, green = high.',
             ha='center', fontsize=9, style='italic', color='gray')

    plt.tight_layout()
    fig.savefig(os.path.join(CHARTS_DIR, 'heatmap_eth_gender.png'), dpi=180, bbox_inches='tight')
    plt.close(fig)
    print("  Saved: heatmap_eth_gender.png")


def _gpa_vs_credits_bubble(stats):
    """Bubble chart: GPA vs Credits by Major — with quadrant zones and smart labels."""
    from matplotlib.patches import FancyBboxPatch
    from adjustText import adjust_text
    import matplotlib.patheffects as pe

    data = stats['gpa_vs_credits']

    gpas = np.array([d['mean_gpa'] for d in data])
    credits = np.array([d['mean_credits'] for d in data])
    counts = np.array([d['count'] for d in data])
    names = [d['Major1'] for d in data]

    overall_gpa = stats['overall_grad_gpa']
    overall_credits = stats['overall_grad_credits']

    fig, ax = plt.subplots(figsize=(13, 7.5))

    # ── Quadrant shading ──
    x_min, x_max = credits.min() - 4, credits.max() + 4
    y_min, y_max = gpas.min() - 0.08, gpas.max() + 0.12

    # Top-left: High GPA, Low Credits (efficient)
    ax.axhspan(overall_gpa, y_max + 0.5, xmin=0,
               xmax=(overall_credits - x_min) / (x_max - x_min),
               alpha=0.06, color='#2E86AB')
    # Top-right: High GPA, High Credits (rigorous + strong)
    ax.axhspan(overall_gpa, y_max + 0.5,
               xmin=(overall_credits - x_min) / (x_max - x_min), xmax=1,
               alpha=0.06, color='#3BB273')
    # Bottom-left: Low GPA, Low Credits
    ax.axhspan(y_min - 0.5, overall_gpa, xmin=0,
               xmax=(overall_credits - x_min) / (x_max - x_min),
               alpha=0.06, color='#F4A261')
    # Bottom-right: Low GPA, High Credits (heavy + struggling)
    ax.axhspan(y_min - 0.5, overall_gpa,
               xmin=(overall_credits - x_min) / (x_max - x_min), xmax=1,
               alpha=0.06, color='#E84855')

    # Quadrant labels
    q_props = dict(fontsize=9, fontstyle='italic', alpha=0.5, ha='center')
    ax.text(x_min + 3, y_max - 0.02, 'Efficient\n(High GPA, Fewer Credits)',
            color='#2E86AB', **q_props)
    ax.text(x_max - 5, y_max - 0.02, 'Rigorous & Strong\n(High GPA, More Credits)',
            color='#3BB273', **q_props)
    ax.text(x_min + 3, y_min + 0.04, 'Lower Performing\n(Low GPA, Fewer Credits)',
            color='#F4A261', **q_props)
    ax.text(x_max - 5, y_min + 0.04, 'Heavy Load\n(Low GPA, More Credits)',
            color='#E84855', **q_props)

    # ── Reference lines (median cross) ──
    ax.axhline(y=overall_gpa, color=BLUE, linestyle='--', linewidth=1.2, alpha=0.4, zorder=1)
    ax.axvline(x=overall_credits, color=BLUE, linestyle='--', linewidth=1.2, alpha=0.4, zorder=1)

    # Label for reference lines
    ax.text(x_max + 0.5, overall_gpa, f'Avg GPA\n{overall_gpa}',
            fontsize=8, color=BLUE, va='center', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor=BLUE, alpha=0.8))
    ax.text(overall_credits, y_min - 0.04, f'Avg Credits: {overall_credits}',
            fontsize=8, color=BLUE, ha='center', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor=BLUE, alpha=0.8))

    # ── Bubbles ──
    # Size: scale so smallest = visible, largest = prominent
    size_scale = 20
    sizes = counts * size_scale

    scatter = ax.scatter(credits, gpas, s=sizes, alpha=0.7,
                          c=gpas, cmap='RdYlGn', edgecolors='white',
                          linewidth=1.2, vmin=2.8, vmax=3.8, zorder=3)

    # ── Smart labels — label all majors with n >= 5, use adjustText if available ──
    texts = []
    for i in range(len(names)):
        if counts[i] >= 4:
            txt = ax.annotate(
                f'{names[i]}',
                (credits[i], gpas[i]),
                textcoords="offset points", xytext=(0, 0),
                fontsize=8, color=NAVY, fontweight='bold', zorder=4,
                path_effects=[pe.withStroke(linewidth=2.5, foreground='white')]
            )
            texts.append(txt)

    # Try to use adjustText for non-overlapping labels
    try:
        adjust_text(texts, ax=ax,
                    arrowprops=dict(arrowstyle='-', color='gray', alpha=0.4, lw=0.5),
                    force_points=(0.5, 0.5), force_text=(0.8, 0.8),
                    expand_points=(1.5, 1.5), expand_text=(1.3, 1.3))
    except Exception:
        pass  # Fall back to overlapping labels if adjustText fails

    # ── Colorbar ──
    cbar = plt.colorbar(scatter, ax=ax, shrink=0.7, pad=0.02)
    cbar.set_label('Average GPA', fontsize=10, color=NAVY)
    cbar.ax.tick_params(labelsize=9)

    # ── Size legend ──
    for s_val in [5, 15, 25]:
        ax.scatter([], [], s=s_val * size_scale, c='gray', alpha=0.3,
                    edgecolors='white', linewidth=1,
                    label=f'n = {s_val}')
    ax.legend(title='Graduates', loc='lower left', fontsize=9,
               title_fontsize=9, framealpha=0.9, edgecolor='lightgray')

    # ── Axes ──
    ax.set_xlim(x_min, x_max + 2)
    ax.set_ylim(y_min, y_max)
    ax.set_xlabel('Average Credit Hours', fontsize=13, color=NAVY, labelpad=10)
    ax.set_ylabel('Average GPA', fontsize=13, color=NAVY, labelpad=10)
    ax.set_title('GPA vs. Credit Hours by Major (Graduates Only)',
                 fontsize=16, fontweight='bold', color=NAVY, pad=15)

    ax.tick_params(colors=NAVY, labelsize=10)
    sns.despine(ax=ax)

    fig.text(0.5, -0.005,
             'Bubble size = number of graduates per major. Dashed lines = overall averages. '
             'Only majors with 3+ graduates shown.',
             ha='center', fontsize=9, style='italic', color='gray')

    plt.tight_layout()
    fig.savefig(os.path.join(CHARTS_DIR, 'gpa_vs_credits_bubble.png'), dpi=180, bbox_inches='tight')
    plt.close(fig)
    print("  Saved: gpa_vs_credits_bubble.png")
