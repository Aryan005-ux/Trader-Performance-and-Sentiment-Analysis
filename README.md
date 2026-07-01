# Primetrade.ai - Trader Performance & Sentiment Analysis

An analytical pipeline and interactive visualization dashboard exploring the relationship between Hyperliquid trader performance and global market sentiment (as measured by the Bitcoin Fear & Greed Index).

This project analyzes **211,218 filled transactions** across **32 unique trader wallets** and **246 digital assets** over a two-year period (May 2023 – May 2025) to identify profitable contrarian behavioral patterns and design algorithmic trading strategies.

Link (deployed): https://flioy-2409-40d4-30db-a2d9-cc63-1e13-adea-f408.free.pinggy.net

---

## 🚀 Quick Start

### 1. Install Dependencies
Ensure you have Python 3.8+ installed. Install the required packages:
```bash
pip install -r requirements.txt
```

### 2. Download Datasets
Download the historical trader and sentiment CSV datasets from Google Drive:
```bash
python download_data.py
```
*Note: This downloads `historical_trader_data.csv` (~47.5 MB) and `fear_greed_index.csv` (~90 KB) into the `data/` directory.*

### 3. Run the Analysis Pipeline
Execute the main analytics script to process the datasets, align timelines, calculate metrics, and group traders:
```bash
python analyze.py
```
*Note: This generates processed JSON datasets under `data/processed/`.*

### 4. Compile Dashboard Data
Compile the processed JSON files into a single JavaScript file to bypass local browser CORS policies:
```bash
python compile_dashboard_data.py
```

### 5. Launch the Dashboard
Open `dashboard/index.html` in any web browser to view the interactive dashboard.
```bash
# On Mac:
open dashboard/index.html
# On Linux:
xdg-open dashboard/index.html
# On Windows:
start dashboard/index.html
```

---

## 📁 Repository Structure

```
.
├── dashboard/
│   ├── index.html            # Premium interactive dark-mode dashboard
│   ├── dashboard_data.js     # Compiled dataset loaded by the HTML frontend
│   └── primetrade_banner.png # Visual banner asset for the dashboard
├── data/
│   ├── historical_trader_data.csv  # Raw Hyperliquid transactions (ignored by git)
│   ├── fear_greed_index.csv        # Raw Fear & Greed indices (ignored by git)
│   └── processed/                  # Processed intermediate JSON outputs (ignored by git)
├── .gitignore                # Git ignore configuration
├── README.md                 # Project documentation
├── requirements.txt          # Python dependencies
├── download_data.py          # Data acquisition script
├── analyze.py                # Core analysis script
└── compile_dashboard_data.py # Data compiler for local CORS bypass
```

---

## 📊 Key Analytical Insights

### 1. The Contrarian Edge of Top Traders ("Smart Money")
Traders were grouped into **Top (Smart)**, **Average**, and **Bottom (Herd)** categories based on total closed PnL.
- **Top Traders** behave in a highly contrarian manner:
  - During **Extreme Fear**, they buy the bottom, opening **84.3% Longs**.
  - During **Extreme Greed**, they distribute, opening **85.9% Shorts** and routing **66.9% of spot orders as sells**.
  - They remain net-profitable across all 5 sentiment regimes.
- **Bottom Traders** suffer from severe behavioral bias:
  - During **Extreme Fear**, they panic-sell, opening **62.1% Shorts** and **86.5% Spot Sells** at market bottoms.
  - During **Greed / Extreme Greed**, they maintain a >90% short ratio, repeatedly attempting to call market tops in strong uptrends, leading to massive squeeze and liquidation losses.

### 2. Trading Volume Spikes on Market Panic
There is a negative correlation (**-0.26**) between daily trading volume and Fear & Greed index values. Trading activity spikes significantly during market panic, driven by herd-like liquidation cascades and smart money accumulation.

---

## 🛠️ Algorithmic Recommendations for Primetrade.ai

1. **Sentiment Regime Rotation**: Dynamically scale spot grid buy orders / reduce short limits during Extreme Fear, and begin scaling short exposure / reducing longs during Extreme Greed.
2. **Herd Counter-Party Strategy**: Identify and track structurally unprofitable retail wallets, automatically opening positions opposite to their trades when they over-leverage or build excessive short exposure in uptrends.
3. **Market Making Spread Optimization**: Automatically widen bid-ask spreads when the Fear & Greed index falls below 30 to capture the elevated fees during panic-driven volume surges while mitigating inventory risk.
