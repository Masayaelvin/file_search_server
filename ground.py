import socket

# Server details
HOST = "135.181.96.160"
PORT = 44445

def search_string(query):
    try:
        # Create a socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            # Connect to the server
            sock.connect((HOST, PORT))
            
            # Send the query (ensure it is properly encoded)
            sock.sendall(query.encode() + b"\n")  # Adding newline for safety
            
            # Receive the response
            response = sock.recv(1024).decode().strip()
            
            return response
    except Exception as e:
        return f"Error: {e}"

# Example usage
query = "example_search_string"  # Replace this with a real search string
response = search_string(query)
print(f"Server response: {response}")
# import matplotlib.pyplot as plt
# import numpy as np

# # Number of lines in the file (simulated dataset sizes)
# file_sizes = [50_000, 100_000, 150_000, 200_000, 250_000, 300_000]

# # Execution times for RRQ=True (Live File Reads)
# line_by_line_rrq_true = [50, 100, 150, 200, 250, 300]
# binary_search_rrq_true = [100, 200, 300, 400, 500, 600]
# mmap_rrq_true = [5, 6, 7, 8, 9, 10]
# hash_rrq_true = [50, 70, 90, 110, 130, 150]
# grep_rrq_true = [60, 120, 180, 240, 300, 360]
# boyer_moore_rrq_true = [400, 500, 600, 700, 800, 900]
# aho_corasick_rrq_true = [80, 100, 120, 140, 160, 180]

# # Execution times for RRQ=False (Cached Search)
# line_by_line_rrq_false = [40, 42, 43, 44, 45, 46]
# binary_search_rrq_false = [0.01, 0.01, 0.01, 0.01, 0.01, 0.01]
# mmap_rrq_false = [8, 8, 8, 8, 8, 8]
# hash_rrq_false = [0.003, 0.003, 0.003, 0.003, 0.003, 0.003]
# grep_rrq_false = [0.004, 0.004, 0.004, 0.004, 0.004, 0.004]
# boyer_moore_rrq_false = [0.002, 0.002, 0.002, 0.002, 0.002, 0.002]
# aho_corasick_rrq_false = [0.002, 0.002, 0.002, 0.002, 0.002, 0.002]

# # Plot the execution times
# plt.figure(figsize=(12, 6))

# # RRQ=True plots
# plt.plot(file_sizes, line_by_line_rrq_true, 'r-o', label="Line-by-Line (RRQ=True)")
# plt.plot(file_sizes, binary_search_rrq_true, 'b-o', label="Binary Search (RRQ=True)")
# plt.plot(file_sizes, mmap_rrq_true, 'g-o', label="MMAP (RRQ=True)")
# plt.plot(file_sizes, hash_rrq_true, 'c-o', label="Hash-Based (RRQ=True)")
# plt.plot(file_sizes, grep_rrq_true, 'm-o', label="Grep-Based (RRQ=True)")
# plt.plot(file_sizes, boyer_moore_rrq_true, 'y-o', label="Boyer-Moore (RRQ=True)")
# plt.plot(file_sizes, aho_corasick_rrq_true, 'k-o', label="Aho-Corasick (RRQ=True)")

# # RRQ=False plots (dotted lines for cached search)
# plt.plot(file_sizes, line_by_line_rrq_false, 'r--s', label="Line-by-Line (RRQ=False)")
# plt.plot(file_sizes, binary_search_rrq_false, 'b--s', label="Binary Search (RRQ=False)")
# plt.plot(file_sizes, mmap_rrq_false, 'g--s', label="MMAP (RRQ=False)")
# plt.plot(file_sizes, hash_rrq_false, 'c--s', label="Hash-Based (RRQ=False)")
# plt.plot(file_sizes, grep_rrq_false, 'm--s', label="Grep-Based (RRQ=False)")
# plt.plot(file_sizes, boyer_moore_rrq_false, 'y--s', label="Boyer-Moore (RRQ=False)")
# plt.plot(file_sizes, aho_corasick_rrq_false, 'k--s', label="Aho-Corasick (RRQ=False)")

# # Labels and Title
# plt.xlabel("Number of Lines in File")
# plt.ylabel("Execution Time (ms)")
# plt.title("Search Algorithm Performance vs. File Size")
# plt.legend()
# plt.grid(True)

# # Show the plot
# plt.show()
