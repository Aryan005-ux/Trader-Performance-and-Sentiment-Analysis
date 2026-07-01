import pandas as pd

def check_merge():
    trader_df = pd.read_csv("data/historical_trader_data.csv")
    fg_df = pd.read_csv("data/fear_greed_index.csv")
    
    # Parse dates
    trader_df['Date'] = pd.to_datetime(trader_df['Timestamp IST'], format='%d-%m-%Y %H:%M').dt.strftime('%Y-%m-%d')
    fg_df['Date'] = fg_df['date'] # it's already YYYY-MM-DD
    
    # Merge
    merged_df = pd.merge(trader_df, fg_df, on='Date', how='inner')
    
    print("Trader DF shape:", trader_df.shape)
    print("Fear Greed DF shape:", fg_df.shape)
    print("Merged DF shape:", merged_df.shape)
    
    unmatched_trader_dates = set(trader_df['Date']) - set(fg_df['Date'])
    print(f"Number of trader dates unmatched: {len(unmatched_trader_dates)}")
    if unmatched_trader_dates:
        print("Sample unmatched dates:", sorted(list(unmatched_trader_dates))[:5])
        
if __name__ == "__main__":
    check_merge()
