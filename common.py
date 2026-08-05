"""Shared setup shared verbatim across most figure/table notebooks.

Only the two blocks that were duplicated near-identically across notebooks
live here: global plot style and the year/week -> date-range boilerplate.
Everything else (queries, data loading, plotting logic) stays in each
notebook.
"""

from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import seaborn as sns


def set_plot_style():
    """Global matplotlib/seaborn style used across the figure notebooks."""
    sns.set_theme(style="ticks")
    plt.rcParams['mathtext.fontset'] = 'custom'
    plt.rcParams['mathtext.rm'] = 'Arial'
    plt.rcParams['mathtext.it'] = 'Arial:italic'


def week_range(year_start, week_start, year_end, week_end):
    """Build the (start date, end date, day list) spanned by ISO weeks [week_start, week_end]."""
    start = datetime.strptime(f'{year_start}-{week_start}-1', "%Y-%W-%w").date()
    end = datetime.strptime(f'{year_end}-{week_end}-1', "%Y-%W-%w").date() + timedelta(6)
    days = [start + timedelta(dt) for dt in range((end - start).days + 1)]
    return start, end, days
