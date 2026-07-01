import json
import os

def compile_data():
    processed_dir = "data/processed/"
    files = {
        'summary_stats': 'summary_stats.json',
        'group_sentiment_summary': 'group_sentiment_summary.json',
        'trader_performance': 'trader_performance.json',
        'daily_metrics': 'daily_metrics.json',
        'coin_performance': 'coin_performance.json'
    }
    
    combined = {}
    for key, filename in files.items():
        filepath = os.path.join(processed_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                combined[key] = json.load(f)
        else:
            print(f"Warning: {filename} not found!")
            
    # Write as a JS file
    js_content = f"const DASHBOARD_DATA = {json.dumps(combined, indent=4)};"
    
    os.makedirs("dashboard", exist_ok=True)
    with open("dashboard/dashboard_data.js", "w") as f:
        f.write(js_content)
        
    print("Successfully compiled all processed data into dashboard/dashboard_data.js")

if __name__ == "__main__":
    compile_data()
