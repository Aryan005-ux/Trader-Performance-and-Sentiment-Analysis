import pandas as pd
import numpy as np
import json
import os

def run_analysis():
    print("Loading datasets...")
    trader_df = pd.read_csv("data/historical_trader_data.csv")
    fg_df = pd.read_csv("data/fear_greed_index.csv")
    
    print("Preprocessing data...")
    # Parse dates
    trader_df['parsed_date'] = pd.to_datetime(trader_df['Timestamp IST'], format='%d-%m-%Y %H:%M')
    trader_df['Date'] = trader_df['parsed_date'].dt.strftime('%Y-%m-%d')
    fg_df['Date'] = fg_df['date']
    
    # Merge datasets
    df = pd.merge(trader_df, fg_df, on='Date', how='inner')
    print(f"Merged dataset shape: {df.shape}")
    
    # Check liquidation directions
    print("Unique Directions in dataset:")
    dir_counts = df['Direction'].value_counts()
    print(dir_counts)
    
    # Define sentiment ordering
    sentiment_order = ['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed']
    
    # Ensure classification is treated as categorical with the correct order
    df['classification'] = pd.Categorical(df['classification'], categories=sentiment_order, ordered=True)
    
    # ----------------------------------------------------
    # 1. OVERALL METRICS BY SENTIMENT REGIME
    # ----------------------------------------------------
    print("\n--- Running Overall Sentiment Analysis ---")
    sentiment_summary = []
    for sentiment in sentiment_order:
        sdf = df[df['classification'] == sentiment]
        if len(sdf) == 0:
            continue
            
        total_pnl = sdf['Closed PnL'].sum()
        total_trades = len(sdf)
        total_volume = sdf['Size USD'].sum()
        avg_trade_size = sdf['Size USD'].mean()
        total_fees = sdf['Fee'].sum()
        
        # Win rate: Closed PnL > 0 / Closed PnL != 0
        realized_trades = sdf[sdf['Closed PnL'] != 0]
        winning_trades = sdf[sdf['Closed PnL'] > 0]
        win_rate = len(winning_trades) / len(realized_trades) if len(realized_trades) > 0 else 0
        
        avg_win = winning_trades['Closed PnL'].mean() if len(winning_trades) > 0 else 0
        losing_trades = sdf[sdf['Closed PnL'] < 0]
        avg_loss = losing_trades['Closed PnL'].mean() if len(losing_trades) > 0 else 0
        
        profit_factor = (winning_trades['Closed PnL'].sum() / abs(losing_trades['Closed PnL'].sum())) if len(losing_trades) > 0 and losing_trades['Closed PnL'].sum() != 0 else 0
        
        # Liquidations
        liquidations = sdf[sdf['Direction'].str.contains('Liquidated', case=False, na=False)]
        liquidation_count = len(liquidations)
        liquidation_pnl_loss = liquidations['Closed PnL'].sum() # PnL at liquidation
        
        sentiment_summary.append({
            'sentiment': sentiment,
            'total_pnl': float(total_pnl),
            'avg_pnl': float(sdf['Closed PnL'].mean()),
            'median_pnl': float(sdf['Closed PnL'].median()),
            'total_trades': int(total_trades),
            'total_volume': float(total_volume),
            'avg_trade_size': float(avg_trade_size),
            'total_fees': float(total_fees),
            'win_rate': float(win_rate),
            'avg_win': float(avg_win),
            'avg_loss': float(avg_loss),
            'profit_factor': float(profit_factor),
            'liquidation_count': int(liquidation_count),
            'liquidation_pnl_loss': float(liquidation_pnl_loss)
        })
        
        print(f"\nRegime: {sentiment}")
        print(f"  Total Trades: {total_trades}")
        print(f"  Total Volume: ${total_volume:,.2f}")
        print(f"  Total Closed PnL: ${total_pnl:,.2f}")
        print(f"  Win Rate: {win_rate*100:.2f}%")
        print(f"  Profit Factor: {profit_factor:.2f}")
        print(f"  Liquidations: {liquidation_count}")
        
    # ----------------------------------------------------
    # 2. TRADER PERFORMANCE CLASSIFICATION (SMART VS. HERD)
    # ----------------------------------------------------
    print("\n--- Classifying Traders (Smart vs. Herd) ---")
    trader_pnl = df.groupby('Account')['Closed PnL'].sum().reset_index()
    # Rank traders
    trader_pnl['Rank'] = trader_pnl['Closed PnL'].rank(ascending=False)
    # Categorize into Top (Smart), Middle (Average), and Bottom (Herd)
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
    print(trader_pnl.sort_values(by='Closed PnL', ascending=False))
    
    # Merge groups back to the main df
    df = pd.merge(df, trader_pnl[['Account', 'Group']], on='Account', how='left')
    
    # Compute metrics for each group across sentiment regimes
    group_sentiment_summary = {}
    for group in ['Top Trader (Smart)', 'Average Trader', 'Bottom Trader (Herd)']:
        group_sentiment_summary[group] = []
        gdf = df[df['Group'] == group]
        
        for sentiment in sentiment_order:
            gsdf = gdf[gdf['classification'] == sentiment]
            if len(gsdf) == 0:
                continue
                
            g_total_pnl = gsdf['Closed PnL'].sum()
            g_total_trades = len(gsdf)
            g_volume = gsdf['Size USD'].sum()
            
            g_realized = gsdf[gsdf['Closed PnL'] != 0]
            g_win = gsdf[gsdf['Closed PnL'] > 0]
            g_win_rate = len(g_win) / len(g_realized) if len(g_realized) > 0 else 0
            
            group_sentiment_summary[group].append({
                'sentiment': sentiment,
                'total_pnl': float(g_total_pnl),
                'avg_pnl': float(gsdf['Closed PnL'].mean()),
                'total_trades': int(g_total_trades),
                'volume': float(g_volume),
                'win_rate': float(g_win_rate)
            })
            
    # ----------------------------------------------------
    # 3. TRADER SPECIFIC DETAIL ANALYSIS
    # ----------------------------------------------------
    trader_summary = {}
    for account in df['Account'].unique():
        adf = df[df['Account'] == account]
        group = adf['Group'].iloc[0]
        
        trader_summary[account] = {
            'account': account,
            'group': group,
            'total_pnl': float(adf['Closed PnL'].sum()),
            'total_trades': len(adf),
            'total_volume': float(adf['Size USD'].sum()),
            'win_rate': float(len(adf[adf['Closed PnL'] > 0]) / len(adf[adf['Closed PnL'] != 0]) if len(adf[adf['Closed PnL'] != 0]) > 0 else 0),
            'regimes': {}
        }
        
        for sentiment in sentiment_order:
            asdf = adf[adf['classification'] == sentiment]
            trader_summary[account]['regimes'][sentiment] = {
                'total_pnl': float(asdf['Closed PnL'].sum()) if len(asdf) > 0 else 0,
                'total_trades': len(asdf),
                'total_volume': float(asdf['Size USD'].sum()) if len(asdf) > 0 else 0,
                'win_rate': float(len(asdf[asdf['Closed PnL'] > 0]) / len(asdf[asdf['Closed PnL'] != 0]) if len(asdf[asdf['Closed PnL'] != 0]) > 0 else 0)
            }

    # ----------------------------------------------------
    # 4. DAILY TIMELINE METRICS
    # ----------------------------------------------------
    daily_df = df.groupby('Date').agg({
        'Closed PnL': 'sum',
        'Size USD': 'sum',
        'Trade ID': 'count',
        'value': 'first', # Fear Greed value
        'classification': 'first'
    }).reset_index().rename(columns={'Trade ID': 'trades_count', 'Closed PnL': 'total_pnl', 'Size USD': 'total_volume'})
    daily_df = daily_df.sort_values(by='Date')
    
    daily_metrics = daily_df.to_dict(orient='records')
    
    # ----------------------------------------------------
    # 5. COIN ANALYSIS BY SENTIMENT
    # ----------------------------------------------------
    coin_sentiment = df.groupby(['Coin', 'classification'], observed=False).agg({
        'Closed PnL': 'sum',
        'Size USD': 'sum',
        'Trade ID': 'count'
    }).reset_index()
    # Find most active and profitable coins
    coin_totals = df.groupby('Coin').agg({'Size USD': 'sum', 'Closed PnL': 'sum'}).reset_index()
    top_coins_by_volume = coin_totals.sort_values(by='Size USD', ascending=False).head(15)['Coin'].tolist()
    
    coin_sentiment_filtered = coin_sentiment[coin_sentiment['Coin'].isin(top_coins_by_volume)]
    coin_summary = []
    for coin in top_coins_by_volume:
        csdf = coin_sentiment_filtered[coin_sentiment_filtered['Coin'] == coin]
        coin_entry = {'coin': coin, 'regimes': {}}
        for idx, row in csdf.iterrows():
            coin_entry['regimes'][str(row['classification'])] = {
                'pnl': float(row['Closed PnL']),
                'volume': float(row['Size USD']),
                'trades': int(row['Trade ID'])
            }
        coin_summary.append(coin_entry)

    # ----------------------------------------------------
    # WRITE EXPORTS TO JSON FOR THE DASHBOARD
    # ----------------------------------------------------
    os.makedirs("data/processed", exist_ok=True)
    
    with open("data/processed/summary_stats.json", "w") as f:
        json.dump(sentiment_summary, f, indent=4)
        
    with open("data/processed/group_sentiment_summary.json", "w") as f:
        json.dump(group_sentiment_summary, f, indent=4)
        
    with open("data/processed/trader_performance.json", "w") as f:
        json.dump(list(trader_summary.values()), f, indent=4)
        
    with open("data/processed/daily_metrics.json", "w") as f:
        json.dump(daily_metrics, f, indent=4)
        
    with open("data/processed/coin_performance.json", "w") as f:
        json.dump(coin_summary, f, indent=4)
        
    print("\nData processed and JSON outputs exported successfully to data/processed/")

if __name__ == "__main__":
    run_analysis()
