import pandas as pd
import json

def calculate_correlation():
    df = pd.read_csv("data/historical_trader_data.csv")
    fg_df = pd.read_csv("data/fear_greed_index.csv")
    
    df['parsed_date'] = pd.to_datetime(df['Timestamp IST'], format='%d-%m-%Y %H:%M')
    df['Date'] = df['parsed_date'].dt.strftime('%Y-%m-%d')
    fg_df['Date'] = fg_df['date']
    
    merged_df = pd.merge(df, fg_df, on='Date', how='inner')
    
    # Trader classification
    trader_pnl = merged_df.groupby('Account')['Closed PnL'].sum().reset_index()
    q75 = trader_pnl['Closed PnL'].quantile(0.75)
    q25 = trader_pnl['Closed PnL'].quantile(0.25)
    
    def classify_trader(pnl):
        if pnl >= q75:
            return 'Smart'
        elif pnl <= q25:
            return 'Herd'
        else:
            return 'Average'
            
    trader_pnl['Group'] = trader_pnl['Closed PnL'].apply(classify_trader)
    merged_df = pd.merge(merged_df, trader_pnl[['Account', 'Group']], on='Account', how='left')
    
    # 1. Overall daily correlation
    daily_all = merged_df.groupby('Date').agg({
        'Closed PnL': 'sum',
        'Size USD': 'sum',
        'Trade ID': 'count',
        'value': 'first'
    }).corr()
    print("--- Daily Correlation Matrix (All Traders) ---")
    print(daily_all['value'])
    
    # 2. Daily correlation by group
    for group in ['Smart', 'Average', 'Herd']:
        gdf = merged_df[merged_df['Group'] == group]
        daily_group = gdf.groupby('Date').agg({
            'Closed PnL': 'sum',
            'Size USD': 'sum',
            'Trade ID': 'count',
            'value': 'first'
        }).corr()
        print(f"\n--- Daily Correlation for {group} Traders ---")
        print(daily_group['value'])

if __name__ == "__main__":
    calculate_correlation()
