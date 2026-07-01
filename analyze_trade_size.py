import pandas as pd

def analyze_trade_size():
    df = pd.read_csv("data/historical_trader_data.csv")
    fg_df = pd.read_csv("data/fear_greed_index.csv")
    
    df['parsed_date'] = pd.to_datetime(df['Timestamp IST'], format='%d-%m-%Y %H:%M')
    df['Date'] = df['parsed_date'].dt.strftime('%Y-%m-%d')
    fg_df['Date'] = fg_df['date']
    
    merged_df = pd.merge(df, fg_df, on='Date', how='inner')
    
    trader_pnl = merged_df.groupby('Account')['Closed PnL'].sum().reset_index()
    q75 = trader_pnl['Closed PnL'].quantile(0.75)
    q25 = trader_pnl['Closed PnL'].quantile(0.25)
    
    def classify_trader(pnl):
        if pnl >= q75:
            return 'Top Trader (Smart)'
        elif pnl <= q25:
            return 'Bottom Trader (Herd)'
        else:
            return 'Average Trader'
            
    trader_pnl['Group'] = trader_pnl['Closed PnL'].apply(classify_trader)
    merged_df = pd.merge(merged_df, trader_pnl[['Account', 'Group']], on='Account', how='left')
    
    sentiment_order = ['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed']
    
    print("--- Average Trade Size (Size USD) by Sentiment and Trader Group ---")
    for group in ['Top Trader (Smart)', 'Average Trader', 'Bottom Trader (Herd)']:
        print(f"\nGroup: {group}")
        gdf = merged_df[merged_df['Group'] == group]
        
        for sentiment in sentiment_order:
            gsdf = gdf[gdf['classification'] == sentiment]
            if len(gsdf) == 0:
                continue
            
            avg_size = gsdf['Size USD'].mean()
            median_size = gsdf['Size USD'].median()
            max_size = gsdf['Size USD'].max()
            
            print(f"  Regime: {sentiment}")
            print(f"    Avg Size: ${avg_size:,.2f} | Median Size: ${median_size:,.2f} | Max Size: ${max_size:,.2f}")

if __name__ == "__main__":
    analyze_trade_size()
