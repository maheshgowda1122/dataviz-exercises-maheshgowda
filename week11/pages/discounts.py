# pages/discounts.py — Diagnose: "How do discounts affect profit?"
# Squiggle level 3: one more step DOWN from products — from sub-categories
# to individual order lines and the discount they were sold at.
# L11 exercise: KPI band only (charts follow in L12).
import streamlit as st
from utils import load_data

df = load_data()
period = f"{df['order_year'].min()}–{df['order_year'].max()}"

discounted = df[df['discount'] > 0]
full_price = df[df['discount'] == 0]

# 1. Share of SALES (dollars, not lines) sold at a discount
share_discounted = discounted['sales'].sum() / df['sales'].sum()

# 2. Margin on discounted lines, and the gap to full-price lines (percentage points)
margin_discounted = discounted['profit'].sum() / discounted['sales'].sum()
margin_full = full_price['profit'].sum() / full_price['sales'].sum()
margin_gap = (margin_discounted - margin_full) * 100

# 3. Order lines that lost money
loss_lines = int((df['profit'] < 0).sum())


def tone(change):
    # CVD-safe deltas: blue = good, orange = needs attention (no red/green)
    return 'blue' if change >= 0 else 'orange'


st.title('How do discounts affect profit?')
st.caption(f'All Superstore order lines, {period}. '
           f'A line counts as discounted when its discount is above 0%.')

c1, c2, c3 = st.columns(3)
c1.metric('Sales sold at a discount', f'{share_discounted:.1%}',
          help=f"${discounted['sales'].sum():,.0f} of ${df['sales'].sum():,.0f} total sales",
          border=True, height='stretch')
# delta starts with '-' when negative, so Streamlit draws a down arrow
c2.metric('Margin on discounted lines', f'{margin_discounted:.1%}',
          f'{margin_gap:+.1f} pts vs full price ({margin_full:.1%})',
          delta_color=tone(margin_gap), border=True, height='stretch')
c3.metric('Loss-making order lines', f'{loss_lines:,}',
          help=f'{loss_lines / len(df):.1%} of all {len(df):,} order lines',
          border=True, height='stretch')
