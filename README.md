# Systematic Sector-Neutral Momentum Alpha Engine

This project implements a Sector-Neutral Momentum strategy that selects top-performing assets within modeled sectors. By incorporating transaction costs, the strategy optimizes the balance between raw alpha generation and real-world portfolio efficiency.

### **Strategy**
The strategy identifies stocks exhibiting the highest 12-1 month momentum within a 20-stock Mega-Cap universe. To prevent unintended industry concentration, the model enforces Sector Neutrality by selecting the top-ranked stock from each of the 6 major sectors (Tech, Finance, Healthcare, Consumer, Energy, and Auto). The momentum is normalized by annualized volatility to isolate persistent growth, while a low-pass filter through a 5-day SMA attenuates daily noise to minimize turnover.


## Performance Analysis
The strategy was backtested from 2019-01-01 to 2026-01-01. By diversifying the sources of momentum across sectors, the framework achieves a superior Annual Return and Sharpe Ratio compared to an equal-weighted baseline.

| Metric | Baseline | Sector-Neutral Strategy | Relative Change |
| :--- | :--- | :--- | :--- |
| **Annual Return** | 26.38% | **33.35%** | **+6.97%** absolute |
| **Annual Vol** | 22.59% | 25.01% | +9.50% |
| **Sharpe Ratio** | 1.15 | **1.33** | **+15.65%** |
| **Max Drawdown** | -32.08% | -34.36% | -7.10% |
| **Daily Turnover** | 0.00% | **2.16%** | N/A |

![Backtest Results](backtest_results.png)

### **Key Results**
* **Annual Return:** The strategy significantly outperformed the equal-weighted baseline achieving an annualized return of 33.35% compared to the baseline's 26.38%.

* **Alpha:** The strategy's ability to outperform the baseline annually proves that selection within sectors is a viable source of alpha generation. Because the portfolio is forced to hold the top stocks in diverse sectors like Energy and Finance alongside Tech, this outperformance is a result of intra-sector selection rather than a bet on a single industry.

* **Sharpe Ratio:** The Sharpe Ratio of 1.33 demonstrates that volatility scaling effectively filters out high-beta noise, identifying assets with the highest return-to-risk persistence.

* **Turnover Optimization:** By filtering daily ranking noise through a 5-day moving average, the daily turnover was compressed to 2.16%. This results in an implied holding period of 46 days, ensuring that transaction costs do not erode the strategy's alpha.

