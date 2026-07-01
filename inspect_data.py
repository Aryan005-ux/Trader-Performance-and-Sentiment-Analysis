import pandas as pd

def inspect():
    trader_df = pd.read_csv("data/historical_trader_data.csv")
    print("Trader Data:")
    print("Shape:", trader_df.shape)
    print("Columns:", trader_df.columns.tolist())
    print("Null values:\n", trader_df.isnull().sum())
    print("\nSample Data:")
    print(trader_df.head(2))
    
    print("\nUnique Accounts:", trader_df['Account'].nunique())
    print("Unique Coins:", trader_df['Coin'].nunique())
    print("Time range (Timestamp IST):", trader_df['Timestamp IST'].min(), "to", trader_df['Timestamp IST'].max())
    print("Time range (Timestamp):", trader_df['Timestamp'].min(), "to", trader_df['Timestamp'].max())
    
    print("\n" + "="*50 + "\n")
    
    fg_df = pd.read_csv("data/fear_greed_index.csv")
    print("Fear & Greed Index Data:")
    print("Shape:", fg_df.shape)
    print("Columns:", fg_df.columns.tolist())
    print("Null values:\n", fg_df.isnull().sum())
    print("\nSample Data:")
    print(fg_df.head(2))
    print("Time range (date):", fg_df['date'].min(), "to", fg_df['date'].max())
    print("Classifications count:\n", fg_df['classification'].value_counts())

if __name__ == "__main__":
    inspect()
