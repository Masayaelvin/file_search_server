import time
import os
import mmap
from typing import Set, Dict, Tuple
# Cache for memory-mapped file
mmap_cache: Dict[str, mmap.mmap] = {}

# File cache storage
file_cache: Dict[str, Set[str]] = {}
file_load_counter: Dict[str, int] = {}

# Cache for sorted files binary search  methd
sorted_file_cache: Dict[str, list] = {}


def load_file_into_cache(file_path: str) -> Set[str]:
    """
    Loads the entire file into memory as a set of lines and tracks load count.

    :param file_path: Path to the file.
    :return: A set containing all unique lines from the file.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File '{file_path}' not found.")

    # Track file load count
    file_load_counter[file_path] = file_load_counter.get(file_path, 0) + 1

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return {line.strip() for line in file}  # Store all lines in a set
    except Exception as e:
        raise RuntimeError(f"Error reading file '{file_path}': {e}")


def search_string_in_file(
        file_path: str,
        search_string: str,
        REREAD_ON_QUERY: bool, client_address) -> str:
    """
    Searches for an exact match of the given string in the -
    specified file, reading line by line.

    :param file_path: Path to the file.
    :param search_string: The string to search for
        (must match a full line).
    :param REREAD_ON_QUERY: Boolean indicating whether
        to reload the file for every search.
    :param client_address: The address of the connected client.
    :return: "STRING EXISTS" if the string is found,
        otherwise "STRING NOT FOUND".
    """
    global file_cache
    start_time = time.perf_counter()

    if REREAD_ON_QUERY:
        lines = load_file_into_cache(file_path)  # Reload file every time
    else:
        if file_path not in file_cache:
            file_cache[file_path] = load_file_into_cache(file_path)
        lines = file_cache[file_path]  # Use cached version

    for line in lines:
        if line == search_string:
            execution_time = (
                time.perf_counter() - start_time) * 1000  # Convert to ms
            log_search(
                search_string,
                execution_time,
                client_address,
                found=True)
            return "STRING EXISTS"

    execution_time = (time.perf_counter() - start_time) * 1000
    log_search(search_string, execution_time, client_address, found=False)
    return "STRING NOT FOUND"


def search_mmap(
        file_path: str,
        search_string: str,
        REREAD_ON_QUERY: bool, client_address) -> str:
    """
    Searches for an exact match using a memory-mapped
        file for faster access.

    :param file_path: Path to the file.
    :param search_string: The string to search
        for (must match a full line).
    :param REREAD_ON_QUERY: Boolean indicating whether
        to reload the file for every search.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global mmap_cache

    start_time = time.perf_counter()
    try:
        # If REREAD_ON_QUERY is True, re-map the file every time
        if REREAD_ON_QUERY or file_path not in mmap_cache:
            with open(file_path, "r+b") as file:
                mm = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
                mmap_cache[file_path] = mm  # Store mmap object in cache
        else:
            # Use cached mmap file if available
            mm = mmap_cache[file_path]

        # Convert search string to bytes for mmap search
        search_bytes = f"{search_string}\n".encode("utf-8")

        if mm.find(search_bytes) != -1:
            execution_time = (
                time.perf_counter() - start_time) * 1000  # Convert to ms
            log_search(
                search_string,
                execution_time,
                client_address,
                found=True)
            return "STRING EXISTS"

        execution_time = (time.perf_counter() - start_time) * 1000
        log_search(search_string, execution_time, client_address, found=False)
        return "STRING NOT FOUND"

    except Exception as e:
        # return f"Error searching file '{file_path}': {e}"
        raise RuntimeError(f"Error searching file '{file_path}': {e}")


def log_search(search_query: str, execution_time: float, client_address,
               found: bool):
    """
    Logs the search details including the query, IP, execution time,
    and timestamp.The logs are written to a dynamically
    created 'logs/search.log' file.

    :param search_query: The search query.
    :param execution_time: The time taken to execute the search.
    :param client_address: The IP and port of the client.
    :param found: Boolean indicating if the string was found.
    """
    # Ensure the logs directory exists
    logs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
    os.makedirs(logs_dir, exist_ok=True)

    # Define the log file path
    log_file_path = os.path.join(logs_dir, "search.log")

    # Create the log message
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    result = "STRING EXISTS" if found else "STRING NOT FOUND"
    a = f"DEBUG: {timestamp} | Client: {client_address} | "
    b = f"Query: '{search_query}' | Result: {result} | "
    c = f"Execution Time: {execution_time:.3f}ms"
    log_message = (a + b + c)
    
    # Print to console (TCP output)
    print(log_message)

    # Write to log file
    with open(log_file_path, "a") as log_file:
        log_file.write(log_message + "\n")
