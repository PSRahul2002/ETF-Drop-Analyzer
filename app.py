import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import io

# Page configuration
st.set_page_config(
    page_title="Indian ETF Drop Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for improved mobile responsiveness
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
        padding: 1rem;
    }
    
    /* Responsive typography */
    .header-text {
        color: #2c3e50;
        font-size: clamp(1.5rem, 5vw, 2.5rem);
        font-weight: bold;
        text-align: center;
        margin-bottom: 0.5rem;
        line-height: 1.2;
    }
    
    .subheader-text {
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
        font-size: clamp(0.9rem, 3vw, 1.1rem);
    }
    
    /* Mobile-friendly buttons */
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        border-radius: 12px;
        padding: 1rem 2rem;
        border: none;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        width: 100%;
        font-size: 1.1rem;
        min-height: 3rem;
        touch-action: manipulation;
    }
    
    .stButton>button:hover {
        background-color: #45a049;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    .stButton>button:active {
        transform: scale(0.98);
    }
    
    /* Download button styling */
    .stDownloadButton>button {
        background-color: #2196F3;
        color: white;
        font-weight: bold;
        border-radius: 12px;
        padding: 1rem 2rem;
        border: none;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        width: 100%;
        font-size: 1.1rem;
        min-height: 3rem;
    }
    
    .stDownloadButton>button:hover {
        background-color: #1976D2;
    }
    
    /* Mobile-optimized input fields */
    .stTextInput>div>div>input,
    .stNumberInput>div>div>input {
        font-size: 1rem;
        padding: 0.75rem;
        border-radius: 8px;
        min-height: 3rem;
    }
    
    /* Date picker optimization */
    .stDateInput>div>div>input {
        font-size: 1rem;
        padding: 0.75rem;
        min-height: 3rem;
    }
    
    /* Info box */
    .info-box {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #2196F3;
        margin: 1rem 0;
        font-size: clamp(0.85rem, 2.5vw, 1rem);
        line-height: 1.6;
    }
    
    /* Metric cards - stack on mobile */
    [data-testid="stMetricValue"] {
        font-size: clamp(1.5rem, 5vw, 2rem);
    }
    
    [data-testid="stMetricLabel"] {
        font-size: clamp(0.85rem, 2.5vw, 1rem);
    }
    
    /* Table responsiveness */
    .stDataFrame {
        width: 100%;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
    }
    
    /* Section headers */
    h3 {
        font-size: clamp(1.2rem, 4vw, 1.5rem);
        margin-top: 1.5rem;
    }
    
    /* Responsive columns - stack on mobile */
    @media (max-width: 768px) {
        [data-testid="column"] {
            width: 100% !important;
            flex: 100% !important;
            max-width: 100% !important;
        }
        
        .main {
            padding: 0.5rem;
        }
        
        .stButton>button,
        .stDownloadButton>button {
            padding: 0.875rem 1.5rem;
            font-size: 1rem;
        }
    }
    
    /* Improve touch targets */
    @media (hover: none) and (pointer: coarse) {
        .stButton>button,
        .stDownloadButton>button {
            min-height: 44px;
            padding: 1rem;
        }
    }
    
    /* Loading spinner */
    .stSpinner > div {
        border-color: #4CAF50 transparent transparent transparent;
    }
    
    /* Section dividers */
    hr {
        margin: 2rem 0;
        border: none;
        border-top: 2px solid #e0e0e0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="header-text">📊 Indian ETF Drop Analyzer</p>', unsafe_allow_html=True)
st.markdown('<p class="subheader-text">Analyze daily price drops for Indian ETFs and Stocks</p>', unsafe_allow_html=True)

# Function to analyze ETF drops
def analyze_etf_drops(ticker_symbol, start_date, end_date, drop_threshold):
    """Analyze ETF drops and return results"""
    if not ticker_symbol.endswith('.NS'):
        ticker_symbol = ticker_symbol + '.NS'
    
    try:
        data = yf.download(ticker_symbol, start=start_date, end=end_date, progress=False)
        
        if data.empty:
            return None, "No data found. Please check the ticker symbol and date range."
        
        data['Daily_Change_%'] = ((data['Close'] - data['Close'].shift(1)) / data['Close'].shift(1)) * 100
        drop_days = data[data['Daily_Change_%'] <= -drop_threshold].copy()
        
        results = {
            'ticker': ticker_symbol,
            'total_trading_days': len(data) - 1,
            'days_with_drop': len(drop_days),
            'percentage_of_days': round((len(drop_days) / (len(data) - 1)) * 100, 2) if len(data) > 1 else 0,
            'drop_details': []
        }
        
        for date, row in drop_days.iterrows():
            results['drop_details'].append({
                'Date': date.strftime('%Y-%m-%d'),
                'Close_Price': float(round(row['Close'], 2)),
                'Daily_Change_%': float(round(row['Daily_Change_%'], 2))
            })
        
        return results, None
    except Exception as e:
        return None, f"Error: {str(e)}"

# Input Section
st.markdown("### 🔧 Input Parameters")

# ETF ticker input
ticker = st.text_input(
    "ETF/Stock Ticker Symbol",
    value="NIFTYBEES",
    help="Enter NSE ticker (e.g., NIFTYBEES, BANKBEES, RELIANCE)",
    placeholder="Enter ticker symbol"
)

# Date inputs - side by side on desktop, stacked on mobile
date_col1, date_col2 = st.columns([1, 1])

default_start = datetime.now() - timedelta(days=365)
default_end = datetime.now()

with date_col1:
    start_date = st.date_input(
        "Start Date",
        value=default_start,
        max_value=default_end
    )

with date_col2:
    end_date = st.date_input(
        "End Date",
        value=default_end,
        min_value=start_date
    )

# Threshold input
threshold = st.number_input(
    "Drop Threshold (%)",
    min_value=0.1,
    max_value=50.0,
    value=2.0,
    step=0.5,
    help="Minimum percentage drop to count"
)

# Popular ETFs section
with st.expander("📋 See Popular Indian ETFs", expanded=False):
    st.markdown("""
    <div class="info-box">
    <b>Common NSE ETFs:</b><br><br>
    • <b>NIFTYBEES</b> - Nifty 50<br>
    • <b>BANKBEES</b> - Bank Nifty<br>
    • <b>JUNIORBEES</b> - Nifty Next 50<br>
    • <b>GOLDBEES</b> - Gold ETF<br>
    • <b>LIQUIDBEES</b> - Liquid Fund<br>
    • <b>MOM30IETF</b> - Momentum 30<br><br>
    <b>For stocks:</b> Use NSE symbol<br>
    (e.g., RELIANCE, TCS, INFY)
    </div>
    """, unsafe_allow_html=True)

# Analyze button
st.markdown("<br>", unsafe_allow_html=True)
if st.button("🚀 Analyze ETF Drops", use_container_width=True):
    with st.spinner("Fetching data and analyzing..."):
        results, error = analyze_etf_drops(
            ticker,
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d'),
            threshold
        )
        
        if error:
            st.error(f"❌ {error}")
        elif results:
            # Store results in session state
            st.session_state['results'] = results
            st.session_state['threshold'] = threshold
            st.success("✅ Analysis complete!")

# Display results if available
if 'results' in st.session_state:
    results = st.session_state['results']
    threshold = st.session_state['threshold']
    
    st.markdown("---")
    st.markdown("### 📊 Analysis Results")
    
    # Metrics in columns - will stack on mobile automatically
    metric_col1, metric_col2, metric_col3 = st.columns(3)
    
    with metric_col1:
        st.metric(
            label="Total Trading Days",
            value=results['total_trading_days']
        )
    
    with metric_col2:
        st.metric(
            label=f"Days with Drop",
            value=results['days_with_drop'],
            delta=f"≥{threshold}%",
            delta_color="inverse"
        )
    
    with metric_col3:
        st.metric(
            label="% of Days",
            value=f"{results['percentage_of_days']}%"
        )
    
    # Display detailed results if available
    if results['drop_details']:
        st.markdown("### 📅 Detailed Drop Days")
        
        # Create DataFrame for display
        df_display = pd.DataFrame(results['drop_details'])
        
        # Mobile-friendly column names
        df_display = df_display.rename(columns={
            'Date': 'Date',
            'Close_Price': 'Price (₹)',
            'Daily_Change_%': 'Change %'
        })
        
        # Display with better mobile formatting
        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Date": st.column_config.TextColumn("Date", width="medium"),
                "Price (₹)": st.column_config.NumberColumn("Price (₹)", format="₹%.2f"),
                "Change %": st.column_config.NumberColumn("Change %", format="%.2f%%")
            }
        )
        
        # Summary text for mobile users
        st.info(f"💡 Found {len(df_display)} days with drops ≥{threshold}% | Swipe left to see all columns →")
        
        # Download section
        st.markdown("---")
        st.markdown("### 📥 Download Report")
        
        # Create Excel file in memory
        output = io.BytesIO()
        df_excel = pd.DataFrame(results['drop_details'])
        df_excel['ETF_Name'] = results['ticker']
        df_excel = df_excel[['ETF_Name', 'Date', 'Daily_Change_%', 'Close_Price']]
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_excel.to_excel(writer, index=False, sheet_name='Drop Analysis')
        
        excel_data = output.getvalue()
        
        # Download button
        ticker_clean = results['ticker'].replace('.NS', '')
        filename = f"{ticker_clean}_drops_{threshold}pct.xlsx"
        
        st.download_button(
            label="📥 Download Excel Report",
            data=excel_data,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    else:
        st.info(f"ℹ️ No days found with drops ≥{threshold}% during this period.")

# Footer
st.markdown("---")
# st.markdown(
#     '<p style="text-align: center; color: #7f8c8d; font-size: clamp(0.8rem, 2vw, 0.9rem); padding: 1rem 0;">'
#     'Data provided by Yahoo Finance<br>Built for Indian Stock Market Analysis'
#     '</p>',
#     unsafe_allow_html=True
# )