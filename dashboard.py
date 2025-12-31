import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Maven Fuzzy Factory Dashboard",
    page_icon="📊",
    layout="wide"
)

# --- COLORS ---
# Data-Ink Ratio + Custom Palette
COLOR_PALETTE = ['#003f5c', '#58508d', '#bc5090', '#ff6361', '#ffa600']

# --- DATA LOADING ---
@st.cache_data
def load_data():
    file_path = 'orders.csv'
    try:
        df = pd.read_csv(file_path)
        df['created_at'] = pd.to_datetime(df['created_at'])
        df['year'] = df['created_at'].dt.year
        df['month_num'] = df['created_at'].dt.month
        df['month_name'] = df['created_at'].dt.strftime('%b')
        df['quarter'] = df['created_at'].dt.to_period('Q').astype(str)
        df['profit_usd'] = df['price_usd'] - df['cogs_usd']
        return df
    except FileNotFoundError:
        st.error(f"File not found: {file_path}. Please make sure 'orders.csv' is in the same directory.")
        return None

df = load_data()

# --- HEADER (Top-Left Corner) ---
st.title("Maven Fuzzy Factory order")

if df is not None:
    # --- METRICS ROW ---
    total_revenue = df['price_usd'].sum()
    total_orders = df.shape[0]
    avg_order_value = total_revenue / total_orders
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Revenue", f"${total_revenue:,.0f}")
    col2.metric("Total Orders", f"{total_orders:,.0f}")
    col3.metric("Avg Order Value", f"${avg_order_value:.2f}")

    st.markdown("---") # Visual separator

    # --- TOP ROW (F-Pattern Primary Focus) ---
    col_quarter, col_growth = st.columns([2, 1])

    with col_quarter:
        # 1. Quarterly Revenue per Order
        quarterly_data = df.groupby('quarter').agg({'price_usd': 'sum', 'order_id': 'count'}).reset_index()
        quarterly_data['revenue_per_order'] = quarterly_data['price_usd'] / quarterly_data['order_id']
        
        fig_quarter = px.line(
            quarterly_data, 
            x='quarter', 
            y='revenue_per_order', 
            title='<b>Quarterly Revenue per Order</b>',
            markers=True,
            color_discrete_sequence=[COLOR_PALETTE[0]] # #003f5c
        )
        fig_quarter.update_layout(
            plot_bgcolor="white",
            xaxis_title=None,
            yaxis_title="USD",
            template="plotly_white" # High data-ink ratio
        )
        st.plotly_chart(fig_quarter, use_container_width=True)

    with col_growth:
        # 2. Yearly Revenue Growth
        yearly_data = df.groupby('year')['price_usd'].sum().reset_index()
        yearly_data['growth_rate'] = yearly_data['price_usd'].pct_change() * 100
        
        # Dual axis chart for Revenue (Bar) and Growth (Line)
        fig_growth = go.Figure()
        
        # Bar: Revenue
        fig_growth.add_trace(go.Bar(
            x=yearly_data['year'],
            y=yearly_data['price_usd'],
            name='Revenue',
            marker_color=COLOR_PALETTE[1] # #58508d
        ))
        
        # Line: Growth
        fig_growth.add_trace(go.Scatter(
            x=yearly_data['year'],
            y=yearly_data['growth_rate'],
            name='Growth %',
            yaxis='y2',
            mode='lines+markers',
            line=dict(color=COLOR_PALETTE[3], width=3) # #ff6361
        ))

        fig_growth.update_layout(
            title='<b>Yearly Revenue & Growth</b>',
            plot_bgcolor="white",
            xaxis=dict(title=None, type='category'),
            yaxis=dict(title='Revenue ($)', showgrid=False),
            yaxis2=dict(title='Growth (%)', overlaying='y', side='right', showgrid=False),
            legend=dict(x=0.01, y=0.99),
            template="plotly_white",
            margin=dict(l=20, r=20, t=50, b=20)
        )
        st.plotly_chart(fig_growth, use_container_width=True)

    # --- SECOND ROW (Details) ---
    st.subheader("Product Seasonality")
    
    # 3. Seasonality (Revenue by Month for each Product)
    # Aggregating by Month Number to sort correctly, but displaying Name
    seasonality_data = df.groupby(['month_num', 'month_name', 'primary_product_id'])['price_usd'].sum().reset_index()
    seasonality_data = seasonality_data.sort_values('month_num')

    fig_season = px.line(
        seasonality_data, 
        x='month_name', 
        y='price_usd', 
        color='primary_product_id',
        title='<b>Monthly Revenue by Product</b>',
        color_discrete_sequence=COLOR_PALETTE, # Cycle through palette
        markers=True
    )
    
    fig_season.update_layout(
         plot_bgcolor="white",
         xaxis_title=None,
         yaxis_title="Total Revenue ($)",
         legend_title="Product ID",
         template="plotly_white"
    )
    st.plotly_chart(fig_season, use_container_width=True)

else:
    st.info("Loading data...")
