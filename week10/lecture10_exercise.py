import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

@st.cache_data
def load_data():
    path = Path(__file__).resolve().parent.parent / 'data' / 'co2_emissions.csv'
    df = pd.read_csv(path)
    df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-01-01')
    return df

df = load_data()

st.set_page_config(page_title="CO2 Emissions Dashboard", page_icon="🌱", layout="wide")
st.title("🌱 CO2 Emissions Explorer")
st.caption("Source: [Our World in Data — CO₂ emissions](https://ourworldindata.org/co2-emissions)")

with st.sidebar:
    st.header("Filters")
    regions = ['All regions'] + sorted(df['Region'].unique())
    selected_region = st.selectbox(label="Region", options=regions)
    if selected_region == 'All regions':
        country_options = sorted(df['Country'].unique())
    else:
        country_options = sorted(df[df['Region'] == selected_region]['Country'].unique())
    selected_countries = st.multiselect(label="Countries", options=country_options,
                                        default=country_options[:3])
    if not selected_countries:
        st.warning("Select at least one country.")
        st.stop()
    year_range = st.slider(label="Year range", min_value=int(df['Year'].min()),
                           max_value=int(df['Year'].max()), value=(2000, 2022))
    st.divider()
    metric = st.radio("Metric", ["Total CO2 (Mt)", "CO2 per capita"])

filtered = (df[df['Country'].isin(selected_countries)]
            .query("@year_range[0] <= Year <= @year_range[1]"))
if filtered.empty:
    st.warning("No data for this selection.")
    st.stop()

y_col = 'CO2_Mt' if metric == "Total CO2 (Mt)" else 'CO2_per_capita'
y_label = 'CO2 Emissions (Mt)' if y_col == 'CO2_Mt' else 'CO2 per Capita'
st.caption(f"{len(selected_countries)} countries | {selected_region} | "
           f"{year_range[0]}–{year_range[1]} | {metric}")

# --- EXERCISE: KPI row ---
first_year = int(filtered['Year'].min())
last_year = int(filtered['Year'].max())
yearly_total = filtered.groupby('Year')['CO2_Mt'].sum()
total_first = yearly_total.loc[first_year]
total_last = yearly_total.loc[last_year]
pct_text = f"{(total_last - total_first) / total_first * 100:+.1f}%" if total_first != 0 else "n/a"
last_year_data = filtered[filtered['Year'] == last_year]
top_row = last_year_data.loc[last_year_data['CO2_Mt'].idxmax()]

kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric(f"Total CO2 in {last_year}", f"{total_last:,.0f} Mt")
kpi2.metric(f"Change {first_year} → {last_year}", pct_text)
kpi3.metric(f"Highest emitter in {last_year}", top_row['Country'],
            help=f"{top_row['CO2_Mt']:,.0f} Mt")
st.divider()

# --- Charts ---
col1, col2 = st.columns(2)
with col1:
    fig1 = px.line(filtered, x='Year', y=y_col, color='Country', labels={y_col: y_label},
                   title=f'{metric} over time', template='plotly_white',
                   hover_name='Country', hover_data={'Country': False},
                   color_discrete_sequence=px.colors.qualitative.Safe)
    fig1.update_layout(font=dict(family='Arial'), xaxis=dict(title=''), showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)
with col2:
    max_year = filtered['Year'].max()
    latest = filtered[filtered['Year'] == max_year].sort_values(y_col)
    fig2 = px.bar(latest, x=y_col, y='Country', orientation='h',
                  color_discrete_sequence=['#2E75B6'], labels={y_col: y_label},
                  title=f"{max_year} ranking", template='plotly_white')
    fig2.update_layout(font=dict(family='Arial'),
                       xaxis=dict(range=[0, latest[y_col].max() * 1.15]))
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, use_container_width=True)
