import pandas as pd

def check_details():
    df = pd.read_csv("data/historical_trader_data.csv")
    print("Unique Directions:", df['Direction'].unique())
    print("Unique Sides:", df['Side'].unique())
    print("Closed PnL describe:\n", df['Closed PnL'].describe())
    print("Size USD describe:\n", df['Size USD'].describe())
    print("Fee describe:\n", df['Fee'].describe())
    
    # Check if there are non-zero Closed PnL rows
    non_zero_pnl = df[df['Closed PnL'] != 0]
    print(f"Number of trades with non-zero Closed PnL: {len(non_zero_pnl)} ({len(non_zero_pnl)/len(df)*100:.2f}%)")
    print(non_zero_pnl[['Account', 'Coin', 'Side', 'Closed PnL']].head(5))
    
    # Parse date to see if parsing is clean
    df['parsed_date'] = pd.to_datetime(df['Timestamp IST'], format='%d-%m-%Y %H:%M')
    print("Parsed Date Min:", df['parsed_date'].min())
    print("Parsed Date Max:", df['parsed_date'].max())

if __name__ == "__main__":
    check_details()
