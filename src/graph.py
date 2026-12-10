import matplotlib.pyplot as plt
import numpy as np

# Data for 10k, 100k, and 250k lines
datasets = ["10k Lines", "100k Lines", "250k Lines"]

# Execution times (ms) when RRQ = True
rrq_true_times = {
    "Line by Line": [5.6, 1306.9, 157.1],
    "Binary Search": [7.6, 95.7, 360.0],
    "Memory Map (mmap)": [1.4, 3.8, 8.5],
    "Hash-Based": [4.4, 32.6, 148.9],
    "Grep": [272.2, 307.5, 363.1],
    "Boyer-Moore": [226.7, 331.0, 838.5],
}

# Execution times (ms) when RRQ = False
rrq_false_times = {
    "Line by Line": [4.8, 47.2, 41.1],
    "Binary Search": [8.1, 95.6, 0.01],
    "Memory Map (mmap)": [0.5, 3.8, 8.3],
    "Hash-Based": [4.6, 32.8, 103.7],
    "Grep": [2.9, 31.9, 0.004],
    "Boyer-Moore": [34.9, 34.9, 1430.1],
}

# Function to generate performance graphs
def plot_performance(data, title, filename):
    plt.figure(figsize=(10, 6))

    for algorithm, times in data.items():
        plt.plot(datasets, times, marker="o", label=algorithm, linestyle="-")

    plt.xlabel("Dataset Size")
    plt.ylabel("Execution Time (ms)")
    plt.title(title)
    plt.legend()
    plt.grid(True)
    plt.yscale("log")  # Log scale for better visualization of differences
    plt.savefig(filename)  # Save as an image file
    plt.show()

# Generate graphs
plot_performance(rrq_true_times, "File Search Performance (RRQ = True)", "performance_rrq_true.png")
plot_performance(rrq_false_times, "File Search Performance (RRQ = False)", "performance_rrq_false.png")
