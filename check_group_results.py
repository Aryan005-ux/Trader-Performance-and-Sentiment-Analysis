import json

def check_group_results():
    with open("data/processed/group_sentiment_summary.json") as f:
        data = json.load(f)
        
    for group, regimes in data.items():
        print(f"\nGroup: {group}")
        for r in regimes:
            print(f"  Regime: {r['sentiment']}")
            print(f"    Total PnL: ${r['total_pnl']:,.2f}")
            print(f"    Avg PnL: ${r['avg_pnl']:.2f}")
            print(f"    Win Rate: {r['win_rate']*100:.2f}%")
            print(f"    Trades: {r['total_trades']}")
            print(f"    Volume: ${r['volume']:,.2f}")

if __name__ == "__main__":
    check_group_results()
