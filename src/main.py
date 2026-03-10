import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

TICKERS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA', 'JPM', 'V', 'UNH', 
           'LLY', 'AVGO', 'HD', 'PG', 'COST', 'MA', 'ADBE', 'BAC', 'PEP', 'XOM']
SMOOTHING_WINDOW = 5 
BP_COST = 0.0010  # 10 basis points per trade

# Sector Mapping 
SECTORS = {
    'AAPL':'Tech', 'MSFT':'Tech', 'GOOGL':'Tech', 'AMZN':'Tech', 'META':'Tech',
    'NVDA':'Tech', 'ADBE':'Tech', 'AVGO':'Tech',
    
    'TSLA':'Auto',
    
    'JPM':'Finance', 'BAC':'Finance', 'V':'Finance', 'MA':'Finance',
    
    'UNH':'Healthcare', 'LLY':'Healthcare',
    
    'HD':'Consumer', 'PG':'Consumer', 'COST':'Consumer', 'PEP':'Consumer',
    
    'XOM':'Energy'
}

# DATA
def get_data():
    raw = yf.download(TICKERS, start="2019-01-01", end="2026-01-01", progress=False)
    df = raw['Close'].stack(future_stack=True).reset_index()
    df.columns = ['Date', 'Ticker', 'Close']
    df['Date'] = pd.to_datetime(df['Date'])
    df['Sector'] = df['Ticker'].map(SECTORS)
    return df.sort_values(['Ticker', 'Date'])

# SIGNAL GENERATION
def generate_signal(df):
    df = df.copy()
    df['log_ret'] = np.log(df['Close'] / df.groupby('Ticker')['Close'].shift(1))
    df['simple_ret'] = df.groupby('Ticker')['Close'].pct_change()
    
    df['mom'] = df.groupby('Ticker')['log_ret'].transform(lambda x: x.shift(21).rolling(231).sum())
    df['vol'] = df.groupby('Ticker')['log_ret'].transform(lambda x: x.rolling(252).std() * np.sqrt(252))
    
    df['raw_signal'] = df['mom'] / (df['vol'] + 1e-8)
    
    df['inst_sig'] = df.groupby('Date')['raw_signal'].transform(
        lambda x: (x - x.mean())/(x.std() + 1e-8)
    )
    
    df['signal'] = df.groupby('Ticker')['inst_sig'].transform(
        lambda x: x.rolling(SMOOTHING_WINDOW).mean()
    )
    
    return df.dropna().copy()

# BACKTEST
def run_backtest(df):
    df = df.copy()
    
    def top_stock_in_sector(x):
        top_idx = x['signal'].idxmax()
        top = pd.Series(0, index=x.index)
        top[top_idx] = 1
        return top

    df['top_sector'] = df.groupby(['Date', 'Sector'], group_keys=False).apply(top_stock_in_sector, include_groups=False)
    df['top_sector'] = df.groupby('Ticker')['top_sector'].shift(1)

    positions = df.pivot(index='Date', columns='Ticker', values='top_sector').fillna(0)
    
    weights = positions.div(positions.sum(axis=1), axis=0).fillna(0)
    
    daily_turnover = weights.diff().abs().sum(axis=1) / 2
    avg_daily_turnover = daily_turnover.mean()
    
    asset_returns = df.pivot(index='Date', columns='Ticker', values='simple_ret')
    raw_strategy_ret = (weights * asset_returns).sum(axis=1)
    
    tc_drag = daily_turnover * BP_COST
    net_strategy_ret = raw_strategy_ret - tc_drag
    
    baseline_ret = asset_returns.mean(axis=1)
    
    return net_strategy_ret, baseline_ret, avg_daily_turnover

# PERFORMANCE METRICS
def calculate_metrics(returns, label, turnover=None):
    cum_ret = (1 + returns).cumprod()
    ann_ret = (cum_ret.iloc[-1] ** (252/len(returns))) - 1
    ann_vol = returns.std() * np.sqrt(252)
    sharpe = ann_ret / (ann_vol + 1e-8)
    max_dd = (cum_ret / cum_ret.cummax() - 1).min()
    
    res = {
        "Portfolio": label, 
        "Ann. Return": f"{ann_ret:.2%}", 
        "Ann. Vol": f"{ann_vol:.2%}",
        "Sharpe": f"{sharpe:.2f}", 
        "Max DD": f"{max_dd:.2%}"
    }
    if turnover is not None:
        res["Daily Turnover"] = f"{turnover:.2%}"
    return res

# MAIN
if __name__ == "__main__":
    data = get_data()
    features = generate_signal(data)
    s_rets, b_rets, turnover = run_backtest(features)

    plt.figure(figsize=(12, 6))
    (1 + s_rets).cumprod().plot(label='Sector-Neutral Momentum Strategy', color='green', lw=2.5)
    (1 + b_rets).cumprod().plot(label='Baseline', color='gray', alpha=0.5, linestyle='--')
    
    plt.title("Growth of $1: Sector-Neutral Momentum Strategy vs Baseline", fontsize=14)
    plt.xlabel("Date")
    plt.ylabel("Portfolio Value ($)")
    plt.legend(loc='upper left')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

    print("\n" + "="*85)
    print(f"PERFORMANCE DASHBOARD")
    print("="*85)
    metrics_df = pd.DataFrame([
        calculate_metrics(s_rets, "Sector-Neutral Top Stocks", turnover), 
        calculate_metrics(b_rets, "Baseline", 0.0)
    ]).set_index("Portfolio")
    print(metrics_df)
    print("="*85)