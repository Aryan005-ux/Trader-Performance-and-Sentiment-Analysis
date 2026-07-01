import pandas as pd

def analyze_positions():
    df = pd.read_csv("data/historical_trader_data.csv")
    fg_df = pd.read_csv("data/fear_greed_index.csv")
    
    # Parse dates
    df['parsed_date'] = pd.to_datetime(df['Timestamp IST'], format='%d-%m-%Y %H:%M')
    df['Date'] = df['parsed_date'].dt.strftime('%Y-%m-%d')
    fg_df['Date'] = fg_df['date']
    
    # Merge
    merged_df = pd.merge(df, fg_df, on='Date', how='inner')
    
    # Classify traders into groups based on total Closed PnL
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
    
    print("--- Open Long vs. Open Short by Sentiment and Trader Group ---")
    for group in ['Top Trader (Smart)', 'Average Trader', 'Bottom Trader (Herd)']:
        print(f"\nGroup: {group}")
        gdf = merged_df[merged_df['Group'] == group]
        
        for sentiment in sentiment_order:
            gsdf = gdf[gdf['classification'] == sentiment]
            if len(gsdf) == 0:
                continue
                
            open_longs = len(gsdf[gsdf['Direction'] == 'Open Long'])
            open_shorts = len(gsdf[gsdf['Direction'] == 'Open Short'])
            total_opens = open_longs + open_shorts
            
            long_ratio = open_longs / total_opens if total_opens > 0 else 0
            short_ratio = open_shorts / total_opens if total_opens > 0 else 0
            
            # Spot buy vs sell for Spot trades (if Direction is 'Buy' or 'Sell')
            spot_buys = len(gsdf[gsdf['Direction'] == 'Buy'])
            spot_sells = len(gsdf[gsdf['Direction'] == 'Sell'])
            total_spots = spot_buys + spot_sells
            spot_buy_ratio = spot_buys / total_spots if total_spots > 0 else 0
            
            print(f"  Regime: {sentiment}")
            print(f"    Open Longs: {open_longs} ({long_ratio*100:.1f}%) | Open Shorts: {open_shorts} ({short_ratio*100:.1f}%)")
            print(f"    Spot Buys:  {spot_buys} ({spot_buy_ratio*100:.1f}%) | Spot Sells:  {spot_sells} ({100-spot_buy_ratio*100:.1f}%)" if total_spots > 0 else "    No spot trades")

if __name__ == "__main__":
    analyze_positions()
