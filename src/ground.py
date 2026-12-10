import pandas as pd

# Data: Execution time ranges (ms) for different search methods at different dataset sizes
data = {
    "Search Algorithm": [
        "Line by Line",
        "Binary Search",
        "Memory Map (mmap)",
        "Hash-Based",
        "Grep",
        "Boyer-Moore"
    ],
    "10k Lines (RRQ=True)": [5.6, 7.6, 1.4, 4.4, 272.2, 226.7],
    "10k Lines (RRQ=False)": [4.8, 8.1, 0.5, 4.6, 2.9, 34.9],
    "100k Lines (RRQ=True)": [1306.9, 95.7, 3.8, 32.6, 307.5, 331.0],
    "100k Lines (RRQ=False)": [47.2, 95.6, 3.8, 32.8, 31.9, 34.9],
    "250k Lines (RRQ=True)": [157.1, 360.0, 8.5, 148.9, 363.1, 838.5],
    "250k Lines (RRQ=False)": [41.1, 0.01, 8.3, 103.7, 0.004, 1430.1]
}

# Create a DataFrame
df = pd.DataFrame(data)

# Convert to table format
print("🔹 File Search Performance Summary (Execution Time in ms) 🔹")
print(df.to_string(index=False))

# Save to CSV (Optional)
df.to_csv("search_performance.csv", index=False)
