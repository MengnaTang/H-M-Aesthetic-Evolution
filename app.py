import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
import io
import base64

st.set_page_config(page_title="H&M Aesthetic Insights", layout="wide")

# ---------- Colour palette ----------
# Global colour for donut and seasonal stacked bar (unchanged)
COLOR_PALETTE = ["#DBDAD1", "#FCBE72", "#59C7B6"]
COLORS = {
    'Budget Basics': COLOR_PALETTE[0],
    'Minimalist Quality': COLOR_PALETTE[1],
    'Pattern Trendy': COLOR_PALETTE[2]
}

# New colour for radar and line charts
state_colours = {
    'Budget Basics': "#A59F99",
    'Minimalist Quality': "#10BCBC",
    'Pattern Trendy': "#FE8631"
}

# ---------- Global styles ----------
st.markdown("""
<style>
    .main { background-color: #f0f0f0; }
    .card {
        background: white;
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 6px 18px rgba(0,0,0,0.06);
        margin-bottom: 1.5rem;
        height: 100%;
    }
    .card h3 {
        margin-top: 0;
        font-weight: 600;
        color: #222;
    }
    img { max-width: 100%; height: auto; }
    div[data-testid="column"] {
        display: flex;
        flex-direction: column;
    }
    div[data-testid="column"] > div[data-testid="stVerticalBlock"] {
        flex: 1;
        display: flex;
        flex-direction: column;
    }
    div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlock"] {
        flex: 1;
    }
</style>
""", unsafe_allow_html=True)

# ---------- Load data ----------
DATA_DIR = Path.cwd() / 'data' / 'processed'

user_states = pd.read_csv(DATA_DIR / 'user_style_states.csv')
monthly_counts = pd.read_csv(DATA_DIR / 'monthly_style_counts.csv', index_col=0)
monthly_counts.index = pd.PeriodIndex(monthly_counts.index.astype(str), freq='M').to_timestamp()

centroids_orig = pd.read_csv(DATA_DIR / 'cluster_centroids.csv', index_col=0)
centroids_orig = centroids_orig.rename(columns={
    'colour_saturation_mean': 'Saturation',
    'pattern_complexity_mean': 'Pattern',
    'structural_complexity_mean': 'Structure',
    'fashion_level_mean': 'Fashion',
    'price_tier': 'Price Tier'
})
centroids_orig.index = ['Budget Basics', 'Minimalist Quality', 'Pattern Trendy']

# Scale four dimensions to [0,2] for visual balance
scaled = centroids_orig.copy()
for col in ['Saturation', 'Pattern', 'Structure', 'Fashion']:
    min_val = centroids_orig[col].min()
    max_val = centroids_orig[col].max()
    if max_val > min_val:
        scaled[col] = (centroids_orig[col] - min_val) / (max_val - min_val) * 2
    else:
        scaled[col] = 0
centroids_plot = scaled

transition_counts = pd.read_csv(DATA_DIR / 'transition_counts.csv', index_col=0)
transition_props = transition_counts.div(transition_counts.sum(axis=1), axis=0)

# Weekly data
try:
    df_trans_with_state = pd.read_pickle(DATA_DIR / 'df_trans_with_state.pkl')
    df_trans_with_state['weekday'] = df_trans_with_state['t_dat'].dt.day_name()
    weekday_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    weekday_data = df_trans_with_state.groupby(['weekday','style_state_name']).size().unstack(fill_value=0)
    weekday_data = weekday_data.reindex(weekday_order)
except FileNotFoundError:
    weekday_data = None

# ---------- Helpers ----------
def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight', dpi=150)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return f'<img src="data:image/png;base64,{img_base64}" />'

def plot_radar():
    """Radar chart with new colour scheme."""
    categories = centroids_plot.columns.tolist()
    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    fig, ax = plt.subplots(figsize=(4, 4), subplot_kw=dict(polar=True))
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    for state in centroids_plot.index:
        values = centroids_plot.loc[state].tolist()
        color = state_colours.get(state, '#999')          # <-- new colour
        angles_plot = angles + [angles[0]]
        values_plot = values + [values[0]]
        ax.plot(angles_plot, values_plot, color=color, linewidth=2, label=state)
        ax.fill(angles_plot, values_plot, alpha=0.08, color=color)

    ax.set_xticks(angles)
    ax.set_xticklabels(categories, size=9)
    ax.set_yticklabels([])
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=8, frameon=False)
    ax.grid(alpha=0.3)
    return fig

def plot_donut():
    """Donut chart with original colours."""
    state_counts = user_states['style_state_name'].value_counts()
    total = len(user_states)
    fig, ax = plt.subplots(figsize=(4, 4))
    wedges, texts, autotexts = ax.pie(
        state_counts.values,
        labels=state_counts.index,
        autopct='%1.1f%%',
        startangle=90,
        colors=[COLORS[s] for s in state_counts.index],
        pctdistance=0.85,
        wedgeprops=dict(width=0.4, edgecolor='white', linewidth=1.5)
    )
    centre_circle = plt.Circle((0, 0), 0.55, fc='white', linewidth=0)
    ax.add_artist(centre_circle)
    ax.text(0, 0.12, 'Total', ha='center', va='center', fontsize=12, fontweight='normal', color='#666666')
    ax.text(0, -0.12, f'{total:,}', ha='center', va='center', fontsize=18, fontweight='bold')
    ax.set(aspect='equal')
    return fig

def plot_filled_line(df, ylabel='', use_monthly=True):
    """Line chart with new colour scheme."""
    fig, ax = plt.subplots(figsize=(7, 3))

    if use_monthly:
        x_orig = mdates.date2num(df.index.to_pydatetime())
        x_plot = mdates.num2date(x_orig)
    else:
        x_orig = np.arange(len(df))
        x_plot = x_orig

    ax.grid(axis='y', alpha=0.2, zorder=0)

    for col in df.columns:
        y = df[col].values.astype(float)
        color = state_colours.get(col, '#999')            # <-- new colour
        ax.plot(x_plot, y, color=color, linewidth=2, zorder=2)

    if use_monthly:
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
    else:
        ax.set_xticks(np.arange(len(df)))
        ax.set_xticklabels(df.index, rotation=0)

    ax.tick_params(axis='both', length=0, labelsize=8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, 82000)
    ax.legend().set_visible(False)
    plt.tight_layout(pad=0.5)
    return fig

def plot_seasonal_stacked():
    """Seasonal stacked bar with original colours."""
    month_to_season = {1:'Winter',2:'Winter',3:'Spring',4:'Spring',5:'Spring',
                       6:'Summer',7:'Summer',8:'Summer',9:'Autumn',10:'Autumn',
                       11:'Autumn',12:'Winter'}
    mc = monthly_counts.copy()
    mc['season'] = [month_to_season[m.month] for m in mc.index]
    seasonal_counts = mc.groupby('season').sum()
    seasonal_props = seasonal_counts.div(seasonal_counts.sum(axis=1), axis=0)
    seasonal_props = seasonal_props.reindex(['Spring','Summer','Autumn','Winter'])
    fig, ax = plt.subplots(figsize=(6, 3))
    seasonal_props.plot(kind='bar', stacked=True, ax=ax,
                        color=[COLORS[s] for s in seasonal_props.columns])
    ax.set_ylabel('Proportion')
    ax.set_xlabel('')
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    ax.legend().set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    return fig

def plot_transition_heatmap():
    """Transition matrix with custom cyan colormap"""
    cmap = LinearSegmentedColormap.from_list('custom_cyan', ['#ffffff', "#018181"], N=256)

    row_labels = [l.replace(' ', '\n') for l in transition_props.index]
    col_labels = [l.replace(' ', '\n') for l in transition_props.columns]

    fig, ax = plt.subplots(figsize=(5, 4))
    cax = ax.matshow(transition_props.values, cmap=cmap, vmin=0, vmax=1)

    ax.xaxis.set_ticks_position('bottom')
    ax.xaxis.set_label_position('bottom')

    ax.set_xticks(range(len(col_labels)))
    ax.set_yticks(range(len(row_labels)))
    ax.set_xticklabels(col_labels, rotation=0, ha='center')
    ax.set_yticklabels(row_labels, rotation=0)

    for i in range(len(row_labels)):
        for j in range(len(col_labels)):
            val = transition_props.iloc[i, j]
            ax.text(j, i, f'{val:.1%}', ha='center', va='center',
                    color='white' if val > 0.5 else 'black', fontsize=9)

    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis='both', length=0, labelsize=8)
    ax.set_title('First → Last Purchase')
    plt.tight_layout()
    return fig

def plot_life_stage_bars():
    events_data = {
        'Maternity': {
            'Structure': (0.643, 0.904),
            'Fashion': (0.737, 0.921),
            'Price': (1.859, 2.308)
        },
        'Office': {
            'Pattern': (0.620, 0.490),
            'Structure': (0.687, 1.002),
            'Price': (1.846, 2.356)
        }
    }

    fig, axes = plt.subplots(1, 2, figsize=(8, 3.5))
    for i, (event, feat_dict) in enumerate(events_data.items()):
        ax = axes[i]
        features = list(feat_dict.keys())
        before = [feat_dict[f][0] for f in features]
        after = [feat_dict[f][1] for f in features]

        x = np.arange(len(features))
        width = 0.35
        ax.bar(x - width/2, before, width, label='Before', color='#B3E4E5')
        ax.bar(x + width/2, after, width, label='After', color='#008A8F')
        ax.set_xticks(x)
        ax.set_xticklabels(features)
        ax.set_title(event)
        ax.legend(fontsize=7, frameon=False)
        ax.grid(axis='y', alpha=0.3)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis='both', length=0)
    plt.tight_layout()
    return fig

# ---------- Title bar ----------
title_bar = """
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
    <h1 style="margin: 0; font-size: 2.2rem; font-weight: 700; color: #222;">H&M Aesthetic Evolution Dashboard</h1>
</div>
"""

st.markdown(title_bar, unsafe_allow_html=True)

# ---------- Layout ----------
col1, col2, col3 = st.columns([1.3, 1.3, 1.4], gap="large")

with col1:
    st.markdown(f'<div class="card"><h3>Style Profiles</h3>{fig_to_base64(plot_radar())}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="card"><h3>User Distribution</h3>{fig_to_base64(plot_donut())}</div>', unsafe_allow_html=True)

with col2:
    st.markdown(f'<div class="card"><h3>Purchases by Month</h3>{fig_to_base64(plot_filled_line(monthly_counts, "Purchases", use_monthly=True))}</div>', unsafe_allow_html=True)
    if weekday_data is not None:
        st.markdown(f'<div class="card"><h3>Purchases by Day of Week</h3>{fig_to_base64(plot_filled_line(weekday_data, "Purchases", use_monthly=False))}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="card"><h3>Purchases by Day of Week</h3><p>Data not available.</p></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="card"><h3>Seasonal Composition</h3>{fig_to_base64(plot_seasonal_stacked())}</div>', unsafe_allow_html=True)

with col3:
    st.markdown(f'<div class="card"><h3>Style Transitions (First → Last)</h3>'
                '<p style="font-size:0.8rem; color:#666;">Percentages show the proportion of users '
                'starting in the row state who ended in the column state.</p>'
                f'{fig_to_base64(plot_transition_heatmap())}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="card"><h3>Life‑Stage Shifts</h3>{fig_to_base64(plot_life_stage_bars())}</div>', unsafe_allow_html=True)