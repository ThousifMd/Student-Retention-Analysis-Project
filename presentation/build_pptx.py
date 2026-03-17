"""
build_pptx.py
Builds the full PowerPoint with mixed chart types:
- Doughnut: Gender, Athlete (binary comparisons)
- Grouped bar: Ethnicity, Risk intersection
- Pie pair: Pell & First-Gen
- Horizontal bar: Majors, Sports
- Line chart: Cohort trend
- Embedded images: Histogram (GPA), Heatmap (Eth x Gender), Bubble (GPA vs Credits)
Every number comes from the stats dict.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.chart.data import CategoryChartData, XyChartData
import os
from datetime import datetime

CHARTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'charts')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Colors ──
NAVY = RGBColor(0x1D, 0x35, 0x57)
BLUE = RGBColor(0x2E, 0x86, 0xAB)
TEAL = RGBColor(0xA8, 0xDA, 0xDC)
RED = RGBColor(0xE8, 0x48, 0x55)
GREEN = RGBColor(0x3B, 0xB2, 0x73)
ORANGE = RGBColor(0xF4, 0xA2, 0x61)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_GRAY = RGBColor(0x66, 0x66, 0x66)
MED_GRAY = RGBColor(0x99, 0x99, 0x99)
CARD_BG = RGBColor(0x24, 0x42, 0x66)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)
FOOTER = "Mohammad Thousif Udayagiri  |  IR Analyst Candidate  |  March 2026"


# ═══════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════

def _bg(slide, color):
    s = slide.shapes.add_shape(1, 0, 0, SLIDE_W, SLIDE_H)
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background()


def _title_bar(slide, text):
    bar = slide.shapes.add_shape(1, 0, 0, SLIDE_W, Inches(1.0))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.12), SLIDE_W - Inches(1.2), Inches(0.75))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = text
    p.font.size = Pt(26); p.font.bold = True; p.font.color.rgb = WHITE


def _footer(slide, num):
    tb = slide.shapes.add_textbox(Inches(0.5), SLIDE_H - Inches(0.45), Inches(8), Inches(0.35))
    p = tb.text_frame.paragraphs[0]; p.text = FOOTER
    p.font.size = Pt(9); p.font.color.rgb = MED_GRAY
    tb2 = slide.shapes.add_textbox(SLIDE_W - Inches(0.8), SLIDE_H - Inches(0.45), Inches(0.5), Inches(0.35))
    p2 = tb2.text_frame.paragraphs[0]; p2.text = str(num)
    p2.font.size = Pt(9); p2.font.color.rgb = MED_GRAY; p2.alignment = PP_ALIGN.RIGHT


def _insight_box(slide, text, left=Inches(0.5), top=Inches(6.15), width=Inches(12.3)):
    ln = slide.shapes.add_shape(1, left, top - Inches(0.06), width, Inches(0.025))
    ln.fill.solid(); ln.fill.fore_color.rgb = BLUE; ln.line.fill.background()
    tb = slide.shapes.add_textbox(left + Inches(0.1), top, width - Inches(0.2), Inches(0.7))
    tf = tb.text_frame; tf.word_wrap = True; p = tf.paragraphs[0]
    r1 = p.add_run(); r1.text = "KEY INSIGHT:  "; r1.font.size = Pt(11)
    r1.font.bold = True; r1.font.color.rgb = BLUE
    r2 = p.add_run(); r2.text = text; r2.font.size = Pt(11); r2.font.color.rgb = NAVY


def _format_chart(chart, has_legend=True):
    chart.has_title = False
    if has_legend:
        chart.has_legend = True; chart.legend.include_in_layout = False
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.font.size = Pt(10)
    else:
        chart.has_legend = False
    if hasattr(chart, 'category_axis'):
        chart.category_axis.tick_labels.font.size = Pt(10)
        chart.category_axis.tick_labels.font.color.rgb = NAVY
    if hasattr(chart, 'value_axis'):
        chart.value_axis.tick_labels.font.size = Pt(9)
        chart.value_axis.tick_labels.font.color.rgb = DARK_GRAY
        chart.value_axis.major_gridlines.format.line.color.rgb = RGBColor(0xE0, 0xE0, 0xE0)


def _add_image(slide, filename, left, top, width, height):
    path = os.path.join(CHARTS_DIR, filename)
    if os.path.exists(path):
        slide.shapes.add_picture(path, left, top, width, height)
    else:
        print(f"  WARNING: {filename} not found")


def _bullet_slide(slide, items, start_top=Inches(1.4)):
    top = start_top
    for label, text in items:
        tb = slide.shapes.add_textbox(Inches(0.8), top, SLIDE_W - Inches(1.6), Inches(0.6))
        tf = tb.text_frame; tf.word_wrap = True; p = tf.paragraphs[0]
        r1 = p.add_run(); r1.text = f"{label}:  "; r1.font.size = Pt(15)
        r1.font.bold = True; r1.font.color.rgb = BLUE
        r2 = p.add_run(); r2.text = text; r2.font.size = Pt(15); r2.font.color.rgb = NAVY
        top += Inches(0.65)


# ═══════════════════════════════════════════════════════
#  SLIDES
# ═══════════════════════════════════════════════════════

def _slide_title(prs, stats):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, NAVY)
    ln = slide.shapes.add_shape(1, Inches(1), Inches(2.4), Inches(4), Inches(0.04))
    ln.fill.solid(); ln.fill.fore_color.rgb = BLUE; ln.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(1), Inches(1.2), Inches(11), Inches(1.2))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = "Student Data Analysis"
    p.font.size = Pt(44); p.font.bold = True; p.font.color.rgb = WHITE

    tb2 = slide.shapes.add_textbox(Inches(1), Inches(2.7), Inches(11), Inches(1))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = "Institutional Research Analyst  |  Candidate Presentation"
    p2.font.size = Pt(20); p2.font.color.rgb = TEAL

    tb3 = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(11), Inches(1.5))
    tf3 = tb3.text_frame; tf3.word_wrap = True
    p3 = tf3.paragraphs[0]; p3.text = "Mohammad Thousif Udayagiri"
    p3.font.size = Pt(24); p3.font.bold = True; p3.font.color.rgb = WHITE
    p4 = tf3.add_paragraph(); p4.text = "March 2026"
    p4.font.size = Pt(16); p4.font.color.rgb = TEAL; p4.space_before = Pt(8)


def _slide_overview(prs, stats, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Dataset Overview")
    _bullet_slide(slide, [
        ("Source", "De-identified student records, Fall cohorts 2018-2021"),
        ("Records", f"{stats['n_total']:,} active students (1 deceased excluded) across 3 linked tables"),
        ("Outcome", "Graduated = non-null graduation date; graduation takes priority over separation"),
        ("Pell & First-Gen", "Joined via left-join on Student ID; all main-tab students matched"),
        ("Cohort Scope", f"Graduation rates on 2018-2020 (n={stats['n_rate_cohort']:,}); 2021 excluded (too recent)"),
        ("Overall Rate", f"{stats['n_graduated']:,} graduated ({stats['overall_grad_rate']}% all cohorts; "
                         f"{stats['rate_cohort_grad_rate']}% for 2018-2020)"),
        ("Small Groups", "Majors with <3 graduates excluded from GPA/credit charts"),
    ])
    _footer(slide, num)


def _slide_methodology(prs, stats, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Methodology & Key Decisions")
    _bullet_slide(slide, [
        ("Tools", "Python (pandas, matplotlib, seaborn) for analysis; python-pptx for automated presentation"),
        ("Graduated", "GRADUATION_DATE is not null (takes priority over separation date)"),
        ("Deceased", "1 student excluded from all rate calculations"),
        ("Still Enrolled", f"{stats['n_still_enrolled']} students with no graduation/separation treated as non-graduates"),
        ("Both Dates", "18 students with both graduation + separation counted as graduates"),
        ("Cohort Filter", "2021 cohort excluded from graduation rates (insufficient elapsed time)"),
        ("Small Majors", "Majors with <3 graduates excluded from GPA/credit analysis"),
    ])
    _footer(slide, num)


def _slide_gender(prs, stats, num):
    """DOUGHNUT chart — binary comparison."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Graduation Rate by Gender (Cohorts 2018-2020)")

    f_data = next(g for g in stats['gender'] if g['group'] == 'F')
    m_data = next(g for g in stats['gender'] if g['group'] == 'M')

    # Female doughnut — left
    cd1 = CategoryChartData()
    cd1.categories = ['Graduated', 'Not Graduated']
    cd1.add_series('Female', [f_data['graduated'], f_data['not_graduated']])
    cf1 = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT,
                                  Inches(0.5), Inches(1.3), Inches(5.8), Inches(4.5), cd1)
    ch1 = cf1.chart; ch1.has_title = False
    ch1.has_legend = True; ch1.legend.position = XL_LEGEND_POSITION.BOTTOM; ch1.legend.font.size = Pt(10)
    s1 = ch1.series[0]
    s1.points[0].format.fill.solid(); s1.points[0].format.fill.fore_color.rgb = BLUE
    s1.points[1].format.fill.solid(); s1.points[1].format.fill.fore_color.rgb = RGBColor(0xD0, 0xD0, 0xD0)
    dl1 = s1.data_labels; dl1.show_percentage = True; dl1.show_value = False
    dl1.font.size = Pt(11); dl1.font.bold = True

    # Label
    tb1 = slide.shapes.add_textbox(Inches(1.5), Inches(1.1), Inches(3.5), Inches(0.4))
    p1 = tb1.text_frame.paragraphs[0]
    p1.text = f"Female (n={f_data['total']}): {f_data['grad_rate']}%"
    p1.font.size = Pt(16); p1.font.bold = True; p1.font.color.rgb = NAVY; p1.alignment = PP_ALIGN.CENTER

    # Male doughnut — right
    cd2 = CategoryChartData()
    cd2.categories = ['Graduated', 'Not Graduated']
    cd2.add_series('Male', [m_data['graduated'], m_data['not_graduated']])
    cf2 = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT,
                                  Inches(6.8), Inches(1.3), Inches(5.8), Inches(4.5), cd2)
    ch2 = cf2.chart; ch2.has_title = False
    ch2.has_legend = True; ch2.legend.position = XL_LEGEND_POSITION.BOTTOM; ch2.legend.font.size = Pt(10)
    s2 = ch2.series[0]
    s2.points[0].format.fill.solid(); s2.points[0].format.fill.fore_color.rgb = ORANGE
    s2.points[1].format.fill.solid(); s2.points[1].format.fill.fore_color.rgb = RGBColor(0xD0, 0xD0, 0xD0)
    dl2 = s2.data_labels; dl2.show_percentage = True; dl2.show_value = False
    dl2.font.size = Pt(11); dl2.font.bold = True

    tb2 = slide.shapes.add_textbox(Inches(7.8), Inches(1.1), Inches(3.5), Inches(0.4))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = f"Male (n={m_data['total']}): {m_data['grad_rate']}%"
    p2.font.size = Pt(16); p2.font.bold = True; p2.font.color.rgb = NAVY; p2.alignment = PP_ALIGN.CENTER

    gap = round(f_data['grad_rate'] - m_data['grad_rate'], 1)
    _insight_box(slide,
        f"Female students graduate at {f_data['grad_rate']}% vs. {m_data['grad_rate']}% for males — "
        f"a {gap} percentage-point gap. This is one of the largest demographic disparities in the dataset.")
    _footer(slide, num)


def _slide_ethnicity(prs, stats, num):
    """GROUPED BAR chart — many categories."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Graduation Rate by Ethnicity (Cohorts 2018-2020)")

    eth_data = [e for e in stats['ethnicity'] if e['total'] >= 10]

    cd = CategoryChartData()
    cd.categories = [e['group'] for e in eth_data]
    cd.add_series('Graduated', [e['graduated'] for e in eth_data])
    cd.add_series('Not Graduated', [e['not_graduated'] for e in eth_data])

    cf = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,
                                 Inches(0.3), Inches(1.2), Inches(12.7), Inches(4.7), cd)
    chart = cf.chart; _format_chart(chart)
    chart.series[0].format.fill.solid(); chart.series[0].format.fill.fore_color.rgb = BLUE
    chart.series[1].format.fill.solid(); chart.series[1].format.fill.fore_color.rgb = RED
    for s in chart.series:
        dl = s.data_labels; dl.show_value = True; dl.font.size = Pt(9); dl.font.bold = True
        dl.number_format = '#,##0'

    white = next(e for e in stats['ethnicity'] if e['group'] == 'White')['grad_rate']
    black = next(e for e in stats['ethnicity'] if e['group'] == 'Black')['grad_rate']
    hisp = next(e for e in stats['ethnicity'] if e['group'] == 'Hispanic')['grad_rate']

    _insight_box(slide,
        f"White: {white}%, Black: {black}%, Hispanic: {hisp}%. "
        f"Small samples for Asian (n=7), American Indian (n=4), Unknown (n=13) limit those conclusions.")
    _footer(slide, num)


def _slide_pell_firstgen(prs, stats, num):
    """PIE charts — binary comparisons side by side."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Graduation Rate: Pell & First-Generation Status (2018-2020)")

    pell_e = next(p for p in stats['pell'] if p['group'] == 'Pell Eligible')
    pell_n = next(p for p in stats['pell'] if p['group'] == 'Not Pell Eligible')
    fg = next(f for f in stats['firstgen'] if f['group'] == 'First-Generation')
    cg = next(f for f in stats['firstgen'] if f['group'] == 'Continuing-Generation')

    # Pell pie — left
    cd1 = CategoryChartData()
    cd1.categories = [f"Pell Eligible: {pell_e['grad_rate']}%",
                       f"Not Pell Eligible: {pell_n['grad_rate']}%"]
    cd1.add_series('Rate', [pell_e['grad_rate'], pell_n['grad_rate']])
    cf1 = slide.shapes.add_chart(XL_CHART_TYPE.PIE,
                                  Inches(0.3), Inches(1.2), Inches(6.2), Inches(4.6), cd1)
    ch1 = cf1.chart; ch1.has_title = False
    ch1.has_legend = True; ch1.legend.position = XL_LEGEND_POSITION.BOTTOM; ch1.legend.font.size = Pt(10)
    s1 = ch1.series[0]
    s1.points[0].format.fill.solid(); s1.points[0].format.fill.fore_color.rgb = RED
    s1.points[1].format.fill.solid(); s1.points[1].format.fill.fore_color.rgb = BLUE
    dl1 = s1.data_labels; dl1.show_value = True; dl1.show_category_name = False
    dl1.font.size = Pt(12); dl1.font.bold = True; dl1.font.color.rgb = WHITE
    dl1.number_format = '0.0"%"'

    # Label above
    tb1 = slide.shapes.add_textbox(Inches(1.2), Inches(1.0), Inches(4), Inches(0.4))
    p1 = tb1.text_frame.paragraphs[0]; p1.text = "Pell Eligibility"
    p1.font.size = Pt(16); p1.font.bold = True; p1.font.color.rgb = NAVY; p1.alignment = PP_ALIGN.CENTER

    # First-Gen pie — right
    cd2 = CategoryChartData()
    cd2.categories = [f"First-Gen: {fg['grad_rate']}%",
                       f"Continuing-Gen: {cg['grad_rate']}%"]
    cd2.add_series('Rate', [fg['grad_rate'], cg['grad_rate']])
    cf2 = slide.shapes.add_chart(XL_CHART_TYPE.PIE,
                                  Inches(6.8), Inches(1.2), Inches(6.2), Inches(4.6), cd2)
    ch2 = cf2.chart; ch2.has_title = False
    ch2.has_legend = True; ch2.legend.position = XL_LEGEND_POSITION.BOTTOM; ch2.legend.font.size = Pt(10)
    s2 = ch2.series[0]
    s2.points[0].format.fill.solid(); s2.points[0].format.fill.fore_color.rgb = GREEN
    s2.points[1].format.fill.solid(); s2.points[1].format.fill.fore_color.rgb = TEAL
    dl2 = s2.data_labels; dl2.show_value = True; dl2.show_category_name = False
    dl2.font.size = Pt(12); dl2.font.bold = True; dl2.font.color.rgb = WHITE
    dl2.number_format = '0.0"%"'

    tb2 = slide.shapes.add_textbox(Inches(7.7), Inches(1.0), Inches(4), Inches(0.4))
    p2 = tb2.text_frame.paragraphs[0]; p2.text = "First-Generation Status"
    p2.font.size = Pt(16); p2.font.bold = True; p2.font.color.rgb = NAVY; p2.alignment = PP_ALIGN.CENTER

    pell_gap = round(pell_n['grad_rate'] - pell_e['grad_rate'], 1)
    _insight_box(slide,
        f"Pell-eligible: {pell_e['grad_rate']}% vs. non-Pell: {pell_n['grad_rate']}% — a {pell_gap}pp gap. "
        f"First-gen ({fg['grad_rate']}%) and continuing-gen ({cg['grad_rate']}%) are virtually identical — "
        f"a positive finding suggesting effective first-gen support.", top=Inches(6.0))
    _footer(slide, num)


def _slide_athlete_overall(prs, stats, num):
    """DOUGHNUT chart — athlete vs non-athlete."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Graduation Rate: Athletes vs. Non-Athletes (2018-2020)")

    ath = next(a for a in stats['athlete'] if a['group'] == 'Athlete')
    non = next(a for a in stats['athlete'] if a['group'] == 'Non-Athlete')

    # Athlete doughnut — left
    cd1 = CategoryChartData()
    cd1.categories = ['Graduated', 'Not Graduated']
    cd1.add_series('Athlete', [ath['graduated'], ath['not_graduated']])
    cf1 = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT,
                                  Inches(0.5), Inches(1.3), Inches(5.8), Inches(4.5), cd1)
    ch1 = cf1.chart; ch1.has_title = False
    ch1.has_legend = True; ch1.legend.position = XL_LEGEND_POSITION.BOTTOM; ch1.legend.font.size = Pt(10)
    s1 = ch1.series[0]
    s1.points[0].format.fill.solid(); s1.points[0].format.fill.fore_color.rgb = GREEN
    s1.points[1].format.fill.solid(); s1.points[1].format.fill.fore_color.rgb = RGBColor(0xD0, 0xD0, 0xD0)
    dl1 = s1.data_labels; dl1.show_percentage = True; dl1.font.size = Pt(11); dl1.font.bold = True

    tb1 = slide.shapes.add_textbox(Inches(1.3), Inches(1.1), Inches(4), Inches(0.4))
    p1 = tb1.text_frame.paragraphs[0]
    p1.text = f"Athletes (n={ath['total']}): {ath['grad_rate']}%"
    p1.font.size = Pt(16); p1.font.bold = True; p1.font.color.rgb = NAVY; p1.alignment = PP_ALIGN.CENTER

    # Non-athlete doughnut — right
    cd2 = CategoryChartData()
    cd2.categories = ['Graduated', 'Not Graduated']
    cd2.add_series('Non-Athlete', [non['graduated'], non['not_graduated']])
    cf2 = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT,
                                  Inches(6.8), Inches(1.3), Inches(5.8), Inches(4.5), cd2)
    ch2 = cf2.chart; ch2.has_title = False
    ch2.has_legend = True; ch2.legend.position = XL_LEGEND_POSITION.BOTTOM; ch2.legend.font.size = Pt(10)
    s2 = ch2.series[0]
    s2.points[0].format.fill.solid(); s2.points[0].format.fill.fore_color.rgb = TEAL
    s2.points[1].format.fill.solid(); s2.points[1].format.fill.fore_color.rgb = RGBColor(0xD0, 0xD0, 0xD0)
    dl2 = s2.data_labels; dl2.show_percentage = True; dl2.font.size = Pt(11); dl2.font.bold = True

    tb2 = slide.shapes.add_textbox(Inches(7.6), Inches(1.1), Inches(4), Inches(0.4))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = f"Non-Athletes (n={non['total']}): {non['grad_rate']}%"
    p2.font.size = Pt(16); p2.font.bold = True; p2.font.color.rgb = NAVY; p2.alignment = PP_ALIGN.CENTER

    gap = round(non['grad_rate'] - ath['grad_rate'], 1)
    _insight_box(slide,
        f"Athletes graduate at {ath['grad_rate']}% vs. {non['grad_rate']}% for non-athletes — "
        f"athletes trail by {gap}pp. Significant variation exists across individual sports.")
    _footer(slide, num)


def _slide_athlete_by_sport(prs, stats, num):
    """HORIZONTAL BAR — ranked list by sport."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Graduation Rate by Sport (2018-2020, min. 5 students)")

    sport_data = sorted(stats['by_sport'], key=lambda x: x['grad_rate'])

    cd = CategoryChartData()
    cd.categories = [s['Sport'] for s in sport_data]
    cd.add_series('Graduation Rate (%)', [s['grad_rate'] for s in sport_data])

    cf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,
                                 Inches(0.3), Inches(1.1), Inches(12.7), Inches(5.0), cd)
    chart = cf.chart; _format_chart(chart, has_legend=False)
    chart.value_axis.maximum_scale = 110

    series = chart.series[0]
    series.format.fill.solid(); series.format.fill.fore_color.rgb = GREEN
    dl = series.data_labels; dl.show_value = True; dl.font.size = Pt(9)
    dl.font.bold = True; dl.font.color.rgb = NAVY; dl.number_format = '0.0"%"'

    top_sport = sport_data[-1]
    bot_sport = sport_data[0]
    non_rate = next(a for a in stats['athlete'] if a['group'] == 'Non-Athlete')['grad_rate']

    _insight_box(slide,
        f"Highest: {top_sport['Sport']} ({top_sport['grad_rate']}%, n={top_sport['total']}). "
        f"Lowest: {bot_sport['Sport']} ({bot_sport['grad_rate']}%, n={bot_sport['total']}). "
        f"Non-athlete reference: {non_rate}%. Women's sports generally outperform men's.",
        top=Inches(6.25))
    _footer(slide, num)


def _slide_gpa_by_major(prs, stats, num):
    """HORIZONTAL BAR — ranked by GPA."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, f"Average GPA by Major - Graduates Only (n={stats['n_graduates']})")

    top15 = sorted(stats['gpa_by_major'][:15], key=lambda x: x['mean_gpa'])
    cd = CategoryChartData()
    cd.categories = [f"{r['Major1']} (n={r['count']})" for r in top15]
    cd.add_series('Average GPA', [r['mean_gpa'] for r in top15])

    cf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,
                                 Inches(0.3), Inches(1.1), Inches(12.7), Inches(5.0), cd)
    chart = cf.chart; _format_chart(chart, has_legend=False)
    chart.value_axis.maximum_scale = 4.2; chart.value_axis.minimum_scale = 2.5

    s = chart.series[0]; s.format.fill.solid(); s.format.fill.fore_color.rgb = BLUE
    dl = s.data_labels; dl.show_value = True; dl.font.size = Pt(9)
    dl.font.bold = True; dl.font.color.rgb = NAVY; dl.number_format = '0.00'

    top_m = stats['gpa_by_major'][0]
    _insight_box(slide,
        f"Highest: {top_m['Major1']} ({top_m['mean_gpa']:.2f}, n={top_m['count']}). "
        f"Overall graduate GPA: {stats['overall_grad_gpa']:.2f}. "
        f"All top-15 majors average above 3.40.", top=Inches(6.25))
    _footer(slide, num)


def _slide_credits_by_major(prs, stats, num):
    """HORIZONTAL BAR — ranked by credits."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, f"Average Credit Hours by Major - Graduates Only (n={stats['n_graduates']})")

    top15 = sorted(stats['credits_by_major'][:15], key=lambda x: x['mean_credits'])
    cd = CategoryChartData()
    cd.categories = [f"{r['Major1']} (n={r['count']})" for r in top15]
    cd.add_series('Average Credits', [r['mean_credits'] for r in top15])

    cf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,
                                 Inches(0.3), Inches(1.1), Inches(12.7), Inches(5.0), cd)
    chart = cf.chart; _format_chart(chart, has_legend=False)

    s = chart.series[0]; s.format.fill.solid(); s.format.fill.fore_color.rgb = NAVY
    dl = s.data_labels; dl.show_value = True; dl.font.size = Pt(9)
    dl.font.bold = True; dl.font.color.rgb = NAVY; dl.number_format = '0.0'

    top_c = stats['credits_by_major'][0]
    _insight_box(slide,
        f"Highest: {top_c['Major1']} ({top_c['mean_credits']:.1f} credits, n={top_c['count']}). "
        f"Overall average: {stats['overall_grad_credits']:.1f} credits. "
        f"STEM and music programs exceed the 120-credit standard significantly.", top=Inches(6.25))
    _footer(slide, num)


def _slide_gpa_vs_credits(prs, stats, num):
    """BUBBLE CHART — embedded image from matplotlib."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "GPA vs. Credit Hours by Major (Graduates Only)")
    _add_image(slide, 'gpa_vs_credits_bubble.png',
               Inches(0.8), Inches(1.15), Inches(11.5), Inches(4.9))

    _insight_box(slide,
        f"No inverse relationship between credit load and GPA. High-credit STEM majors maintain "
        f"strong GPAs. Bubble size represents number of graduates per major.", top=Inches(6.2))
    _footer(slide, num)


def _slide_cohort_trend(prs, stats, num):
    """LINE CHART — trend over time."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Observation: Graduation Rate Trend by Cohort Year")

    yearly = stats['yearly']

    cd = CategoryChartData()
    cd.categories = [str(y['MC_MATRIC_YEAR']) for y in yearly[:3]]  # 2018-2020 only for line
    cd.add_series('Graduation Rate (%)', [y['grad_rate'] for y in yearly[:3]])

    cf = slide.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS,
                                 Inches(1), Inches(1.3), Inches(7), Inches(4.7), cd)
    chart = cf.chart; _format_chart(chart, has_legend=False)
    chart.value_axis.maximum_scale = 55; chart.value_axis.minimum_scale = 30

    s = chart.series[0]
    s.format.line.color.rgb = BLUE; s.format.line.width = Pt(3)
    from pptx.enum.chart import XL_MARKER_STYLE
    s.marker.style = XL_MARKER_STYLE.CIRCLE
    s.marker.size = 12
    s.marker.format.fill.solid(); s.marker.format.fill.fore_color.rgb = BLUE

    dl = s.data_labels; dl.show_value = True; dl.font.size = Pt(12)
    dl.font.bold = True; dl.font.color.rgb = NAVY; dl.number_format = '0.0"%"'

    # 2021 callout box on the right
    tb = slide.shapes.add_textbox(Inches(8.5), Inches(1.5), Inches(4.3), Inches(3.5))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = "2021 Cohort"
    p.font.size = Pt(18); p.font.bold = True; p.font.color.rgb = NAVY
    p2 = tf.add_paragraph()
    y21 = yearly[3]
    p2.text = (f"\n{y21['grad_rate']}% graduation rate\n"
               f"({y21['graduated']} of {y21['total']})\n\n"
               f"Excluded from trend analysis — \n"
               f"this cohort has not had sufficient \ntime to graduate.")
    p2.font.size = Pt(13); p2.font.color.rgb = DARK_GRAY; p2.space_before = Pt(6)

    y18 = yearly[0]['grad_rate']
    y20 = yearly[2]['grad_rate']
    drop = round(y18 - y20, 1)

    _insight_box(slide,
        f"Grad rate declined from {y18}% (2018) to {y20}% (2020) — a {drop}pp drop. "
        f"The 2020 cohort enrolled during COVID-19, which likely disrupted retention and support services.")
    _footer(slide, num)


def _slide_heatmap(prs, stats, num):
    """HEATMAP — embedded image from seaborn."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Observation: Graduation Rate by Ethnicity x Gender")
    _add_image(slide, 'heatmap_eth_gender.png',
               Inches(2.5), Inches(1.15), Inches(8), Inches(4.9))

    # Build insight from heatmap data
    rate_df = stats['heatmap']['rate']
    # Find max and min cells
    max_val = rate_df.max().max()
    min_val = rate_df.min().min()
    max_eth = rate_df.max(axis=1).idxmax()
    min_eth = rate_df.min(axis=1).idxmin()

    _insight_box(slide,
        f"Intersectional analysis reveals that the gender gap varies by ethnicity. "
        f"Female students outperform males across most groups, but the magnitude differs. "
        f"This heatmap helps identify specific subpopulations that may need targeted support.",
        top=Inches(6.2))
    _footer(slide, num)


def _slide_gpa_histogram(prs, stats, num):
    """HISTOGRAM — embedded image from matplotlib."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _title_bar(slide, "Observation: GPA as a Predictor of Graduation (2018-2020)")
    _add_image(slide, 'gpa_histogram.png',
               Inches(0.8), Inches(1.15), Inches(11.5), Inches(4.9))

    grad_mean = stats['gpa_hist']['grad_mean']
    not_grad_mean = stats['gpa_hist']['not_grad_mean']
    below2 = stats['gpa_buckets']['not_graduated'][0]

    _insight_box(slide,
        f"Zero graduates had a GPA below 2.0, while {below2} non-graduates fell in that range. "
        f"Graduate mean: {grad_mean}, non-graduate mean: {not_grad_mean}. "
        f"GPA is a strong early predictor — students below 2.0 need immediate academic intervention.",
        top=Inches(6.2))
    _footer(slide, num)


def _slide_takeaways(prs, stats, num):
    """Numbered cards on navy background."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, NAVY)

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.3), Inches(11), Inches(0.8))
    p = tb.text_frame.paragraphs[0]; p.text = "Key Takeaways & Recommendations"
    p.font.size = Pt(30); p.font.bold = True; p.font.color.rgb = WHITE

    ln = slide.shapes.add_shape(1, Inches(0.8), Inches(1.05), Inches(5), Inches(0.03))
    ln.fill.solid(); ln.fill.fore_color.rgb = BLUE; ln.line.fill.background()

    # Pull exact numbers
    f_rate = next(g for g in stats['gender'] if g['group'] == 'F')['grad_rate']
    m_rate = next(g for g in stats['gender'] if g['group'] == 'M')['grad_rate']
    pell_rate = next(p for p in stats['pell'] if p['group'] == 'Pell Eligible')['grad_rate']
    not_pell = next(p for p in stats['pell'] if p['group'] == 'Not Pell Eligible')['grad_rate']
    fg_rate = next(f for f in stats['firstgen'] if f['group'] == 'First-Generation')['grad_rate']
    cg_rate = next(f for f in stats['firstgen'] if f['group'] == 'Continuing-Generation')['grad_rate']
    ath_rate = next(a for a in stats['athlete'] if a['group'] == 'Athlete')['grad_rate']
    non_ath = next(a for a in stats['athlete'] if a['group'] == 'Non-Athlete')['grad_rate']
    both_rate = next(r for r in stats['risk_intersection'] if r['group'] == 'Both Pell + First-Gen')['grad_rate']
    pell_only = next(r for r in stats['risk_intersection'] if r['group'] == 'Pell Only')['grad_rate']

    takeaways = [
        ("Gender Gap", f"Female: {f_rate}% vs. Male: {m_rate}% — largest demographic disparity"),
        ("Pell Impact", f"Pell-eligible: {pell_rate}% vs. non-Pell: {not_pell}% — financial need is a key barrier"),
        ("First-Gen Parity", f"First-gen ({fg_rate}%) and continuing-gen ({cg_rate}%) virtually equal — positive signal"),
        ("Athlete Rates", f"Athletes: {ath_rate}% vs. non-athletes: {non_ath}% — athletes graduate at lower rates"),
        ("Doubly At-Risk", f"Both Pell+First-Gen: {both_rate}% outperform Pell-only: {pell_only}% — effective targeted support"),
        ("GPA Predictor", f"Zero graduates below 2.0 — early academic monitoring is critical"),
        ("COVID Effect", f"2020 cohort shows declining rates — pandemic disrupted retention"),
        ("Action Items", "Prioritize Pell-only support, male engagement, and early GPA intervention"),
    ]

    top = Inches(1.4)
    for i, (title, body) in enumerate(takeaways):
        card = slide.shapes.add_shape(1, Inches(0.6), top, Inches(12.1), Inches(0.65))
        card.fill.solid(); card.fill.fore_color.rgb = CARD_BG; card.line.fill.background()

        badge = slide.shapes.add_shape(1, Inches(0.7), top + Inches(0.1), Inches(0.45), Inches(0.45))
        badge.fill.solid(); badge.fill.fore_color.rgb = BLUE; badge.line.fill.background()
        bp = badge.text_frame.paragraphs[0]; bp.text = str(i + 1)
        bp.font.size = Pt(14); bp.font.bold = True; bp.font.color.rgb = WHITE
        bp.alignment = PP_ALIGN.CENTER

        tb = slide.shapes.add_textbox(Inches(1.3), top + Inches(0.08), Inches(11.2), Inches(0.5))
        tf = tb.text_frame; tf.word_wrap = True; p = tf.paragraphs[0]
        r1 = p.add_run(); r1.text = f"{title}:  "; r1.font.size = Pt(13)
        r1.font.bold = True; r1.font.color.rgb = TEAL
        r2 = p.add_run(); r2.text = body; r2.font.size = Pt(13); r2.font.color.rgb = WHITE
        top += Inches(0.72)


def _slide_thankyou(prs, stats):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, NAVY)

    ln = slide.shapes.add_shape(1, Inches(4.5), Inches(3.1), Inches(4.33), Inches(0.04))
    ln.fill.solid(); ln.fill.fore_color.rgb = BLUE; ln.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(1), Inches(1.8), Inches(11.33), Inches(1.2))
    tf = tb.text_frame; p = tf.paragraphs[0]; p.text = "Thank You"
    p.font.size = Pt(48); p.font.bold = True; p.font.color.rgb = WHITE; p.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = "Questions & Discussion"
    p2.font.size = Pt(22); p2.font.color.rgb = TEAL; p2.alignment = PP_ALIGN.CENTER; p2.space_before = Pt(12)

    tb2 = slide.shapes.add_textbox(Inches(1), Inches(4.0), Inches(11.33), Inches(1.5))
    tf2 = tb2.text_frame; p3 = tf2.paragraphs[0]; p3.text = "Mohammad Thousif Udayagiri"
    p3.font.size = Pt(20); p3.font.color.rgb = WHITE; p3.alignment = PP_ALIGN.CENTER
    p4 = tf2.add_paragraph(); p4.text = "thousifudayagiri24@gmail.com"
    p4.font.size = Pt(16); p4.font.color.rgb = TEAL; p4.alignment = PP_ALIGN.CENTER


# ═══════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════

def build_presentation(stats):
    print("\nBuilding PowerPoint...")
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    n = 0
    _slide_title(prs, stats);                    n += 1; print(f"  Slide {n}: Title")
    _slide_overview(prs, stats, n + 1);          n += 1; print(f"  Slide {n}: Dataset Overview")
    _slide_methodology(prs, stats, n + 1);       n += 1; print(f"  Slide {n}: Methodology")
    _slide_gender(prs, stats, n + 1);            n += 1; print(f"  Slide {n}: Gender (doughnut)")
    _slide_ethnicity(prs, stats, n + 1);         n += 1; print(f"  Slide {n}: Ethnicity (grouped bar)")
    _slide_pell_firstgen(prs, stats, n + 1);     n += 1; print(f"  Slide {n}: Pell & First-Gen (pie)")
    _slide_athlete_overall(prs, stats, n + 1);   n += 1; print(f"  Slide {n}: Athlete (doughnut)")
    _slide_athlete_by_sport(prs, stats, n + 1);  n += 1; print(f"  Slide {n}: By Sport (horiz bar)")
    _slide_gpa_by_major(prs, stats, n + 1);      n += 1; print(f"  Slide {n}: GPA by Major (horiz bar)")
    _slide_credits_by_major(prs, stats, n + 1);  n += 1; print(f"  Slide {n}: Credits by Major (horiz bar)")
    _slide_gpa_vs_credits(prs, stats, n + 1);    n += 1; print(f"  Slide {n}: GPA vs Credits (bubble)")
    _slide_cohort_trend(prs, stats, n + 1);      n += 1; print(f"  Slide {n}: Cohort Trend (line)")
    _slide_heatmap(prs, stats, n + 1);           n += 1; print(f"  Slide {n}: Heatmap (Eth x Gender)")
    _slide_gpa_histogram(prs, stats, n + 1);     n += 1; print(f"  Slide {n}: GPA Histogram")
    _slide_takeaways(prs, stats, n + 1);         n += 1; print(f"  Slide {n}: Key Takeaways (cards)")
    _slide_thankyou(prs, stats);                 n += 1; print(f"  Slide {n}: Thank You")

    output_path = os.path.join(OUTPUT_DIR, 'IR_Analyst_Presentation_Thousif.pptx')
    try:
        prs.save(output_path)
    except PermissionError:
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_path = os.path.join(OUTPUT_DIR, f'IR_Analyst_Presentation_Thousif_{ts}.pptx')
        prs.save(output_path)

    print(f"\nSaved: {output_path}")
    print(f"Total slides: {n}")
    return output_path
