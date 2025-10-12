import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime
from datetime import timedelta

# Page configuration
st.set_page_config(
    page_title="Flipkart Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #047BD5;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #047BD5;
    }
    .section-header {
        font-size: 1.5rem;
        color: #047BD5;
        margin: 2rem 0 1rem 0;
        border-bottom: 2px solid #047BD5;
        padding-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🛒 Flipkart Sales Dashboard</div>', unsafe_allow_html=True)

# Generate sample data
@st.cache_data
def generate_sample_data():
    np.random.seed(42)
    
    # Date range for the last 12 months
    end_date = datetime.datetime.now()
    start_date = end_date - timedelta(days=365)
    dates = pd.date_range(start_date, end_date, freq='D')
    
    # Products categories
    categories = ['Electronics', 'Fashion', 'Home & Kitchen', 'Books', 'Beauty', 'Sports']
    
    # Generate sample data
    data = []
    for date in dates:
        for category in categories:
            orders = np.random.poisson(50)
            revenue = np.random.normal(50000, 15000)
            customers = np.random.poisson(45)
            returns = np.random.poisson(3)
            
            data.append({
                'date': date,
                'category': category,
                'orders': max(0, orders),
                'revenue': max(0, revenue),
                'customers': max(0, customers),
                'returns': max(0, returns)
            })
    
    return pd.DataFrame(data)

# Load data
df = generate_sample_data()

# Sidebar filters
st.sidebar.header("📊 Dashboard Filters")

# Date range filter
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(df['date'].min(), df['date'].max()),
    min_value=df['date'].min(),
    max_value=df['date'].max()
)

# Category filter
categories = st.sidebar.multiselect(
    "Select Categories",
    options=df['category'].unique(),
    default=df['category'].unique()
)

# Filter data based on selections
if len(date_range) == 2:
    filtered_df = df[
        (df['date'] >= pd.to_datetime(date_range[0])) & 
        (df['date'] <= pd.to_datetime(date_range[1])) &
        (df['category'].isin(categories))
    ]
else:
    filtered_df = df[df['category'].isin(categories)]

# KPI Cards
st.markdown('<div class="section-header">📈 Key Performance Indicators</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_revenue = filtered_df['revenue'].sum()
    revenue_growth = ((filtered_df[filtered_df['date'] >= filtered_df['date'].max() - timedelta(days=30)]['revenue'].sum() / 
                      filtered_df[filtered_df['date'] >= filtered_df['date'].max() - timedelta(days=60)]['revenue'].sum()) - 1) * 100
    
    st.markdown(f"""
    <div class="metric-card">
        <h3>Total Revenue</h3>
        <h2>₹{total_revenue:,.0f}</h2>
        <p style="color: {'green' if revenue_growth > 0 else 'red'};">
            {'↑' if revenue_growth > 0 else '↓'} {abs(revenue_growth):.1f}% vs previous period
        </p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    total_orders = filtered_df['orders'].sum()
    order_growth = ((filtered_df[filtered_df['date'] >= filtered_df['date'].max() - timedelta(days=30)]['orders'].sum() / 
                    filtered_df[filtered_df['date'] >= filtered_df['date'].max() - timedelta(days=60)]['orders'].sum()) - 1) * 100
    
    st.markdown(f"""
    <div class="metric-card">
        <h3>Total Orders</h3>
        <h2>{total_orders:,}</h2>
        <p style="color: {'green' if order_growth > 0 else 'red'};">
            {'↑' if order_growth > 0 else '↓'} {abs(order_growth):.1f}% vs previous period
        </p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    total_customers = filtered_df['customers'].sum()
    customer_growth = ((filtered_df[filtered_df['date'] >= filtered_df['date'].max() - timedelta(days=30)]['customers'].sum() / 
                       filtered_df[filtered_df['date'] >= filtered_df['date'].max() - timedelta(days=60)]['customers'].sum()) - 1) * 100
    
    st.markdown(f"""
    <div class="metric-card">
        <h3>Total Customers</h3>
        <h2>{total_customers:,}</h2>
        <p style="color: {'green' if customer_growth > 0 else 'red'};">
            {'↑' if customer_growth > 0 else '↓'} {abs(customer_growth):.1f}% vs previous period
        </p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    return_rate = (filtered_df['returns'].sum() / filtered_df['orders'].sum()) * 100
    prev_return_rate = (df[df['date'] >= df['date'].max() - timedelta(days=60)]['returns'].sum() / 
                       df[df['date'] >= df['date'].max() - timedelta(days=60)]['orders'].sum()) * 100
    return_change = return_rate - prev_return_rate
    
    st.markdown(f"""
    <div class="metric-card">
        <h3>Return Rate</h3>
        <h2>{return_rate:.1f}%</h2>
        <p style="color: {'red' if return_change > 0 else 'green'};">
            {'↑' if return_change > 0 else '↓'} {abs(return_change):.1f}% vs previous period
        </p>
    </div>
    """, unsafe_allow_html=True)

# Charts and Visualizations
st.markdown('<div class="section-header">📊 Sales Trends & Analysis</div>', unsafe_allow_html=True)

# Row 1: Revenue Trend and Category Performance
col1, col2 = st.columns(2)

with col1:
    # Monthly Revenue Trend
    monthly_revenue = filtered_df.groupby(pd.Grouper(key='date', freq='M'))['revenue'].sum().reset_index()
    
    fig_revenue = px.line(
        monthly_revenue, 
        x='date', 
        y='revenue',
        title='📈 Monthly Revenue Trend',
        labels={'revenue': 'Revenue (₹)', 'date': 'Month'}
    )
    fig_revenue.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    st.plotly_chart(fig_revenue, use_container_width=True)

with col2:
    # Revenue by Category
    category_revenue = filtered_df.groupby('category')['revenue'].sum().reset_index()
    
    fig_category = px.pie(
        category_revenue,
        values='revenue',
        names='category',
        title='🛍️ Revenue Distribution by Category',
        hole=0.4
    )
    fig_category.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_category, use_container_width=True)

# Row 2: Daily Metrics and Performance
col1, col2 = st.columns(2)

with col1:
    # Daily Orders and Revenue (Dual Axis)
    daily_metrics = filtered_df.groupby('date').agg({
        'orders': 'sum',
        'revenue': 'sum'
    }).reset_index()
    
    fig_dual = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig_dual.add_trace(
        go.Scatter(x=daily_metrics['date'], y=daily_metrics['orders'], 
                  name="Orders", line=dict(color='#047BD5')),
        secondary_y=False,
    )
    
    fig_dual.add_trace(
        go.Scatter(x=daily_metrics['date'], y=daily_metrics['revenue'], 
                  name="Revenue", line=dict(color='#FF9900')),
        secondary_y=True,
    )
    
    fig_dual.update_layout(
        title_text="📊 Daily Orders vs Revenue",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    
    fig_dual.update_xaxes(title_text="Date")
    fig_dual.update_yaxes(title_text="Orders", secondary_y=False)
    fig_dual.update_yaxes(title_text="Revenue (₹)", secondary_y=True)
    
    st.plotly_chart(fig_dual, use_container_width=True)

with col2:
    # Category Performance Heatmap
    category_monthly = filtered_df.copy()
    category_monthly['month'] = category_monthly['date'].dt.to_period('M')
    heatmap_data = category_monthly.groupby(['category', 'month']).agg({
        'revenue': 'sum',
        'orders': 'sum'
    }).reset_index()
    heatmap_data['month'] = heatmap_data['month'].astype(str)
    
    fig_heatmap = px.density_heatmap(
        heatmap_data,
        x='month',
        y='category',
        z='revenue',
        title='🔥 Revenue Heatmap by Category & Month',
        color_continuous_scale='Blues'
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

# Row 3: Advanced Analytics
st.markdown('<div class="section-header">🔍 Advanced Analytics</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    # Customer Behavior Analysis
    weekly_metrics = filtered_df.groupby(pd.Grouper(key='date', freq='W')).agg({
        'orders': 'sum',
        'customers': 'sum',
        'revenue': 'sum'
    }).reset_index()
    weekly_metrics['avg_order_value'] = weekly_metrics['revenue'] / weekly_metrics['orders']
    
    fig_customer = px.scatter(
        weekly_metrics,
        x='orders',
        y='avg_order_value',
        size='revenue',
        color='revenue',
        title='🎯 Customer Behavior: Orders vs Average Order Value',
        labels={'orders': 'Weekly Orders', 'avg_order_value': 'Average Order Value (₹)'}
    )
    st.plotly_chart(fig_customer, use_container_width=True)

with col2:
    # Performance Comparison by Category
    category_comparison = filtered_df.groupby('category').agg({
        'revenue': 'sum',
        'orders': 'sum',
        'returns': 'sum'
    }).reset_index()
    category_comparison['return_rate'] = (category_comparison['returns'] / category_comparison['orders']) * 100
    
    fig_comparison = go.Figure()
    
    fig_comparison.add_trace(go.Bar(
        name='Revenue',
        x=category_comparison['category'],
        y=category_comparison['revenue'],
        yaxis='y',
        offsetgroup=1
    ))
    
    fig_comparison.add_trace(go.Scatter(
        name='Return Rate',
        x=category_comparison['category'],
        y=category_comparison['return_rate'],
        yaxis='y2',
        mode='lines+markers',
        line=dict(color='red')
    ))
    
    fig_comparison.update_layout(
        title='📊 Category Performance: Revenue vs Return Rate',
        xaxis=dict(title='Category'),
        yaxis=dict(title='Revenue (₹)', side='left'),
        yaxis2=dict(title='Return Rate (%)', side='right', overlaying='y'),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    
    st.plotly_chart(fig_comparison, use_container_width=True)

# Additional Metrics Section
st.markdown('<div class="section-header">📋 Detailed Metrics</div>', unsafe_allow_html=True)

# Summary statistics
col1, col2, col3 = st.columns(3)

with col1:
    avg_order_value = filtered_df['revenue'].sum() / filtered_df['orders'].sum()
    st.metric("Average Order Value", f"₹{avg_order_value:.2f}")

with col2:
    conversion_rate = (filtered_df['orders'].sum() / filtered_df['customers'].sum()) * 100
    st.metric("Conversion Rate", f"{conversion_rate:.1f}%")

with col3:
    revenue_per_customer = filtered_df['revenue'].sum() / filtered_df['customers'].sum()
    st.metric("Revenue per Customer", f"₹{revenue_per_customer:.2f}")

# Data table
st.subheader("📋 Raw Data Sample")
st.dataframe(filtered_df.head(100), use_container_width=True)

# Download option
csv = filtered_df.to_csv(index=False)
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=csv,
    file_name="flipkart_sales_data.csv",
    mime="text/csv"
)

# Footer
st.markdown("---")
st.markdown("**Flipkart Sales Dashboard** | Built with Streamlit | Power BI Style Analytics")

# Sidebar additional information
st.sidebar.markdown("---")
st.sidebar.subheader("ℹ️ About")
st.sidebar.info(
    "This dashboard provides comprehensive analytics for Flipkart sales performance, "
    "tracking key metrics across different product categories and time periods."

)
