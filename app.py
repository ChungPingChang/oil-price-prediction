import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# 輔助函數
def calculate_rsi(prices, period=14):
    """計算RSI指標"""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(prices, fast=12, slow=26, signal=9):
    """計算MACD指標"""
    ema_fast = prices.ewm(span=fast, adjust=False).mean()
    ema_slow = prices.ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    macd_signal = macd.ewm(span=signal, adjust=False).mean()
    return macd, macd_signal

# 頁面配置
st.set_page_config(
    page_title="原油價格預測系統",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 標題
st.title("🛢️ 原油價格預測系統")
st.markdown("---")

# 側邊欄配置
st.sidebar.header("⚙️ 配置參數")

# 選擇原油類型
oil_type = st.sidebar.selectbox(
    "選擇原油類型",
    ["CL=F (WTI原油)", "BZ=F (布倫特原油)"],
    index=0
)

ticker = "CL=F" if oil_type == "CL=F (WTI原油)" else "BZ=F"

# 選擇時間範圍
period_options = {
    "1個月": "1mo",
    "3個月": "3mo",
    "6個月": "6mo",
    "1年": "1y",
    "2年": "2y",
    "5年": "5y",
    "最大": "max"
}

period = st.sidebar.selectbox(
    "選擇歷史數據時間範圍",
    list(period_options.keys()),
    index=3
)

# 預測天數
forecast_days = st.sidebar.slider(
    "預測未來天數",
    min_value=1,
    max_value=30,
    value=7,
    step=1
)

# 載入數據
@st.cache_data(ttl=3600)  # 快取1小時
def load_data(ticker, period):
    """載入原油價格數據"""
    try:
        oil = yf.Ticker(ticker)
        hist = oil.history(period=period_options[period])
        return hist
    except Exception as e:
        st.error(f"載入數據時出錯: {str(e)}")
        return None

# 顯示載入狀態
with st.spinner("正在載入數據..."):
    data = load_data(ticker, period)

if data is not None and not data.empty:
    # 數據預處理
    data = data.reset_index()
    data['Date'] = pd.to_datetime(data['Date'])
    
    # 主內容區域
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        current_price = data['Close'].iloc[-1]
        st.metric("當前價格", f"${current_price:.2f}")
    
    with col2:
        price_change = data['Close'].iloc[-1] - data['Close'].iloc[-2]
        price_change_pct = (price_change / data['Close'].iloc[-2]) * 100
        st.metric(
            "24小時變化",
            f"${price_change:.2f}",
            f"{price_change_pct:.2f}%"
        )
    
    with col3:
        high_52w = data['High'].max()
        st.metric("歷史最高", f"${high_52w:.2f}")
    
    with col4:
        low_52w = data['Low'].min()
        st.metric("歷史最低", f"${low_52w:.2f}")
    
    st.markdown("---")
    
    # 圖表標籤頁
    tab1, tab2, tab3 = st.tabs(["📈 價格走勢", "📊 技術指標", "🔮 價格預測"])
    
    with tab1:
        st.subheader("歷史價格走勢圖")
        
        # 創建交互式圖表
        fig = go.Figure()
        
        # 添加收盤價線
        fig.add_trace(go.Scatter(
            x=data['Date'],
            y=data['Close'],
            mode='lines',
            name='收盤價',
            line=dict(color='#1f77b4', width=2)
        ))
        
        # 添加移動平均線
        ma_20 = data['Close'].rolling(window=20).mean()
        ma_50 = data['Close'].rolling(window=min(50, len(data)//2)).mean()
        
        fig.add_trace(go.Scatter(
            x=data['Date'],
            y=ma_20,
            mode='lines',
            name='MA20',
            line=dict(color='orange', width=1, dash='dash')
        ))
        
        if len(data) > 50:
            fig.add_trace(go.Scatter(
                x=data['Date'],
                y=ma_50,
                mode='lines',
                name='MA50',
                line=dict(color='red', width=1, dash='dash')
            ))
        
        fig.update_layout(
            title=f"{oil_type} 價格走勢",
            xaxis_title="日期",
            yaxis_title="價格 (USD)",
            hovermode='x unified',
            height=500,
            template='plotly_white'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 顯示數據表格
        with st.expander("查看原始數據"):
            st.dataframe(data[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].tail(20))
    
    with tab2:
        st.subheader("技術指標分析")
        
        # 計算技術指標
        data['RSI'] = calculate_rsi(data['Close'], 14)
        data['MACD'], data['MACD_signal'] = calculate_macd(data['Close'])
        
        # RSI 圖表
        fig_rsi = go.Figure()
        fig_rsi.add_trace(go.Scatter(
            x=data['Date'],
            y=data['RSI'],
            mode='lines',
            name='RSI',
            line=dict(color='purple', width=2)
        ))
        fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="超買 (70)")
        fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="超賣 (30)")
        fig_rsi.update_layout(
            title="RSI 指標 (14日)",
            xaxis_title="日期",
            yaxis_title="RSI",
            height=300,
            template='plotly_white'
        )
        st.plotly_chart(fig_rsi, use_container_width=True)
        
        # MACD 圖表
        fig_macd = go.Figure()
        fig_macd.add_trace(go.Bar(
            x=data['Date'],
            y=data['MACD'] - data['MACD_signal'],
            name='MACD 柱狀圖',
            marker_color='blue'
        ))
        fig_macd.add_trace(go.Scatter(
            x=data['Date'],
            y=data['MACD'],
            mode='lines',
            name='MACD',
            line=dict(color='blue', width=2)
        ))
        fig_macd.add_trace(go.Scatter(
            x=data['Date'],
            y=data['MACD_signal'],
            mode='lines',
            name='信號線',
            line=dict(color='red', width=2)
        ))
        fig_macd.update_layout(
            title="MACD 指標",
            xaxis_title="日期",
            yaxis_title="MACD",
            height=300,
            template='plotly_white'
        )
        st.plotly_chart(fig_macd, use_container_width=True)
    
    with tab3:
        st.subheader("價格預測")
        
        # 預測模型
        from sklearn.linear_model import LinearRegression
        from sklearn.preprocessing import StandardScaler
        
        # 準備數據
        prices = data['Close'].values
        
        # 創建特徵（使用過去N天的價格作為特徵）
        lookback = min(30, len(prices) // 2)
        X, y = [], []
        
        for i in range(lookback, len(prices)):
            X.append(prices[i-lookback:i])
            y.append(prices[i])
        
        X = np.array(X)
        y = np.array(y)
        
        if len(X) > 0:
            # 訓練模型
            model = LinearRegression()
            model.fit(X, y)
            
            # 生成預測
            last_prices = prices[-lookback:]
            predictions = []
            current_input = last_prices.copy()
            
            for _ in range(forecast_days):
                next_pred = model.predict([current_input])[0]
                predictions.append(next_pred)
                current_input = np.append(current_input[1:], next_pred)
            
            # 創建預測日期
            last_date = data['Date'].iloc[-1]
            future_dates = [last_date + timedelta(days=i+1) for i in range(forecast_days)]
            
            # 繪製預測圖
            fig_pred = go.Figure()
            
            # 歷史數據
            fig_pred.add_trace(go.Scatter(
                x=data['Date'],
                y=data['Close'],
                mode='lines',
                name='歷史價格',
                line=dict(color='#1f77b4', width=2)
            ))
            
            # 預測數據
            fig_pred.add_trace(go.Scatter(
                x=future_dates,
                y=predictions,
                mode='lines+markers',
                name='預測價格',
                line=dict(color='red', width=2, dash='dash'),
                marker=dict(size=8)
            ))
            
            fig_pred.update_layout(
                title=f"未來 {forecast_days} 天價格預測",
                xaxis_title="日期",
                yaxis_title="價格 (USD)",
                hovermode='x unified',
                height=500,
                template='plotly_white'
            )
            
            st.plotly_chart(fig_pred, use_container_width=True)
            
            # 顯示預測結果表格
            pred_df = pd.DataFrame({
                '日期': future_dates,
                '預測價格 (USD)': [f"${p:.2f}" for p in predictions],
                '變化 (%)': [f"{((p - current_price) / current_price * 100):.2f}%" for p in predictions]
            })
            
            st.dataframe(pred_df, use_container_width=True)
            
            # 預測摘要
            st.info(f"""
            **預測摘要:**
            - 當前價格: ${current_price:.2f}
            - {forecast_days}天後預測價格: ${predictions[-1]:.2f}
            - 預期變化: ${predictions[-1] - current_price:.2f} ({(predictions[-1] - current_price) / current_price * 100:.2f}%)
            """)
        else:
            st.warning("數據不足，無法進行預測。請選擇更長的時間範圍。")
    
else:
    st.error("無法載入數據，請檢查網路連接或稍後重試。")

# 頁腳
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>數據來源: Yahoo Finance | 預測僅供參考，不構成投資建議</p>
    </div>
    """,
    unsafe_allow_html=True
)

