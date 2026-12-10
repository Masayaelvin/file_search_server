import time
import os
import mmap
import subprocess
import bisect
from typing import Set, Dict, Tuple
from ahocorasick import Automaton

# Cache for Aho-Corasick search
ac_file_cache: Dict[str, Set[str]] = {}

# Cache for Boyer-Moore search
bm_file_cache: Dict[str, Set[str]] = {}

# Cache for grep-based search
grep_file_cache: Dict[str, Set[str]] = {}


# Cache for hash-based search
hash_file_cache: Dict[str, Set[str]] = {}

# Cache for file contents regex search method
regex_file_cache: Dict[str, Set[str]] = {}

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

def search_string_in_file(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match of the given string in the specified file, reading line by line.

    :param file_path: Path to the file.
    :param search_string: The string to search for (must match a full line).
    :param REREAD_ON_QUERY: Boolean indicating whether to reload the file for every search.
    :param client_address: The address of the connected client.
    :return: "STRING EXISTS" if the string is found, otherwise "STRING NOT FOUND".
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
            execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
            log_search(search_string, execution_time, found=True)
            return "STRING EXISTS"

    execution_time = (time.perf_counter() - start_time) * 1000
    log_search(search_string, execution_time, found=False)
    return "STRING NOT FOUND"



def search_binary(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using Binary Search on a sorted file.
    
    :param file_path: Path to the file.
    :param search_string: The string to search for.
    :param REREAD_ON_QUERY: Whether to reload and sort the file on each search.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global sorted_file_cache
    start_time = time.perf_counter()

    if REREAD_ON_QUERY or file_path not in sorted_file_cache:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                lines = sorted(set(line.strip() for line in file))  # ✅ Sort the file in memory
            sorted_file_cache[file_path] = lines  # Store in cache
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")
    else:
        lines = sorted_file_cache[file_path]  # Use cached sorted lines
    

    # Perform Binary Search
    index = bisect.bisect_left(lines, search_string)
    found = index < len(lines) and lines[index] == search_string

    execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
    log_search(search_string, execution_time, found)

    return "STRING EXISTS" if found else "STRING NOT FOUND"

def search_mmap(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using a memory-mapped file for faster access.

    :param file_path: Path to the file.
    :param search_string: The string to search for (must match a full line).
    :param REREAD_ON_QUERY: Boolean indicating whether to reload the file for every search.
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
            execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
            log_search(search_string, execution_time, found=True)
            return "STRING EXISTS"

        execution_time = (time.perf_counter() - start_time) * 1000
        log_search(search_string, execution_time, found=False)
        return "STRING NOT FOUND"

    except Exception as e:
        raise RuntimeError(f"Error searching file '{file_path}': {e}")

def search_hash_based(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using a hash-based lookup (Python set).
    If REREAD_ON_QUERY is False, it caches the file for ultra-fast O(1) lookups.

    :param file_path: Path to the file.
    :param search_string: The string to search for.
    :param REREAD_ON_QUERY: Whether to reload the file for every search.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global hash_file_cache
    start_time = time.perf_counter()

    # If REREAD_ON_QUERY is True, reload the file every time
    if REREAD_ON_QUERY or file_path not in hash_file_cache:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                hash_file_cache[file_path] = {line.strip() for line in file}  # Store lines in a set
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")

    # Perform O(1) set lookup
    found = search_string in hash_file_cache[file_path]

    execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"

def search_grep(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using Linux 'grep' command.
    Uses caching when REREAD_ON_QUERY is False.

    :param file_path: Path to the file.
    :param search_string: The exact string to search for.
    :param REREAD_ON_QUERY: Determines whether to reload the file each time.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global grep_file_cache
    start_time = time.perf_counter()

    # ✅ Use cached data if `REREAD_ON_QUERY` is False
    if not REREAD_ON_QUERY:
        if file_path not in grep_file_cache:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    grep_file_cache[file_path] = {line.strip() for line in file}  # Cache the file as a set
            except Exception as e:
                raise RuntimeError(f"Error reading file '{file_path}': {e}")

        found = search_string in grep_file_cache[file_path]  # O(1) lookup

    else:
        try:
            # ✅ Use `grep -Fx` for exact line match (fast!)
            grep_command = f"grep -Fx '{search_string}' {file_path}"

            # ✅ Run grep in a subprocess
            result = subprocess.run(grep_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            found = result.returncode == 0  # `grep` return code 0 means match found

        except Exception as e:
            raise RuntimeError(f"Error executing grep command: {e}")

    execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"

def log_search( search_query: str, execution_time: float, found: bool):
    """
    Logs the search details including the query, IP, execution time, and timestamp.

    :param client_address: The IP and port of the client.
    :param search_query: The search query.
    :param execution_time: The time taken to execute the search.
    :param found: Boolean indicating if the string was found.
    """
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    result = "STRING EXISTS" if found else "STRING NOT FOUND"
    log_message = (f"DEBUG: {timestamp} | Query: '{search_query}' "
                   f"| Result: {result} | Execution Time: {execution_time:.3f}ms")
    print(log_message)  # Print to console (TCP output)
    with open("logs/search.log", "a") as log_file:
        log_file.write(log_message + "\n")
        
        
#########

from typing import Dict, Set
import time

# Cache for Boyer-Moore search
bm_file_cache: Dict[str, Set[str]] = {}

def build_bad_character_table(pattern: str) -> Dict[str, int]:
    """
    Preprocess the pattern to build the bad character table for Boyer-Moore algorithm.

    :param pattern: The search pattern.
    :return: A dictionary mapping each character in the pattern to its last occurrence index.
    """
    table = {}
    length = len(pattern)
    for i in range(length - 1):  # Last character is not included
        table[pattern[i]] = length - 1 - i
    return table

def boyer_moore_search(text: str, pattern: str) -> bool:
    """
    Searches for an exact match of 'pattern' in 'text' using Boyer-Moore algorithm.

    :param text: The text to search in.
    :param pattern: The search pattern.
    :return: True if the pattern is found, otherwise False.
    """
    m = len(pattern)
    n = len(text)

    if m == 0:
        return False  # Empty pattern is invalid

    bad_char_table = build_bad_character_table(pattern)
    i = 0  # Index in text

    while i <= n - m:
        j = m - 1  # Start from the end of the pattern
        while j >= 0 and pattern[j] == text[i + j]:
            j -= 1

        if j < 0:
            return True  # Match found

        # Move the pattern forward based on the bad character heuristic
        shift = bad_char_table.get(text[i + m - 1], m)  # Default shift is full pattern length
        i += shift

    return False

def search_boyer_moore(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using the Boyer-Moore algorithm.
    Uses caching when REREAD_ON_QUERY is False.

    :param file_path: Path to the file.
    :param search_string: The exact string to search for.
    :param REREAD_ON_QUERY: Determines whether to reload the file each time.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global bm_file_cache
    start_time = time.perf_counter()

    # ✅ Cache the file if REREAD_ON_QUERY is False
    if not REREAD_ON_QUERY:
        if file_path not in bm_file_cache:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    bm_file_cache[file_path] = {line.strip() for line in file}
            except Exception as e:
                raise RuntimeError(f"Error reading file '{file_path}': {e}")

        found = search_string in bm_file_cache[file_path]  # O(1) lookup

    else:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                for line in file:
                    if boyer_moore_search(line.strip(), search_string):
                        found = True
                        break
                else:
                    found = False
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")

    execution_time = (time.perf_counter() - start_time) * 1000
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"


def search_aho_corasick(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using the Aho-Corasick algorithm.
    Uses caching when REREAD_ON_QUERY is False.

    :param file_path: Path to the file.
    :param search_string: The exact string to search for.
    :param REREAD_ON_QUERY: Determines whether to reload the file each time.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global ac_file_cache
    start_time = time.perf_counter()

    # ✅ Cache the file if REREAD_ON_QUERY is False
    if not REREAD_ON_QUERY:
        if file_path not in ac_file_cache:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    ac_file_cache[file_path] = {line.strip() for line in file}
            except Exception as e:
                raise RuntimeError(f"Error reading file '{file_path}': {e}")

        found = search_string in ac_file_cache[file_path]  # O(1) lookup

    else:
        try:
            automaton = Automaton()
            automaton.add_word(search_string, search_string)
            automaton.make_automaton()

            with open(file_path, "r", encoding="utf-8") as file:
                for line in file:
                    for _, found_word in automaton.iter(line.strip()):
                        if found_word == search_string:
                            found = True
                            break
                else:
                    found = False
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")

    execution_time = (time.perf_counter() - start_time) * 1000
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"


import time
import os
import mmap
import subprocess
import bisect
from typing import Set, Dict, Tuple
from ahocorasick import Automaton

# Cache for Aho-Corasick search
ac_file_cache: Dict[str, Set[str]] = {}

# Cache for Boyer-Moore search
bm_file_cache: Dict[str, Set[str]] = {}

# Cache for grep-based search
grep_file_cache: Dict[str, Set[str]] = {}


# Cache for hash-based search
hash_file_cache: Dict[str, Set[str]] = {}

# Cache for file contents regex search method
regex_file_cache: Dict[str, Set[str]] = {}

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

def search_string_in_file(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match of the given string in the specified file, reading line by line.

    :param file_path: Path to the file.
    :param search_string: The string to search for (must match a full line).
    :param REREAD_ON_QUERY: Boolean indicating whether to reload the file for every search.
    :param client_address: The address of the connected client.
    :return: "STRING EXISTS" if the string is found, otherwise "STRING NOT FOUND".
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
            execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
            log_search(search_string, execution_time, found=True)
            return "STRING EXISTS"

    execution_time = (time.perf_counter() - start_time) * 1000
    log_search(search_string, execution_time, found=False)
    return "STRING NOT FOUND"



def search_binary(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using Binary Search on a sorted file.
    
    :param file_path: Path to the file.
    :param search_string: The string to search for.
    :param REREAD_ON_QUERY: Whether to reload and sort the file on each search.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global sorted_file_cache
    start_time = time.perf_counter()

    if REREAD_ON_QUERY or file_path not in sorted_file_cache:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                lines = sorted(set(line.strip() for line in file))  # ✅ Sort the file in memory
            sorted_file_cache[file_path] = lines  # Store in cache
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")
    else:
        lines = sorted_file_cache[file_path]  # Use cached sorted lines
    

    # Perform Binary Search
    index = bisect.bisect_left(lines, search_string)
    found = index < len(lines) and lines[index] == search_string

    execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
    log_search(search_string, execution_time, found)

    return "STRING EXISTS" if found else "STRING NOT FOUND"

def search_mmap(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using a memory-mapped file for faster access.

    :param file_path: Path to the file.
    :param search_string: The string to search for (must match a full line).
    :param REREAD_ON_QUERY: Boolean indicating whether to reload the file for every search.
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
            execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
            log_search(search_string, execution_time, found=True)
            return "STRING EXISTS"

        execution_time = (time.perf_counter() - start_time) * 1000
        log_search(search_string, execution_time, found=False)
        return "STRING NOT FOUND"

    except Exception as e:
        raise RuntimeError(f"Error searching file '{file_path}': {e}")

def search_hash_based(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using a hash-based lookup (Python set).
    If REREAD_ON_QUERY is False, it caches the file for ultra-fast O(1) lookups.

    :param file_path: Path to the file.
    :param search_string: The string to search for.
    :param REREAD_ON_QUERY: Whether to reload the file for every search.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global hash_file_cache
    start_time = time.perf_counter()

    # If REREAD_ON_QUERY is True, reload the file every time
    if REREAD_ON_QUERY or file_path not in hash_file_cache:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                hash_file_cache[file_path] = {line.strip() for line in file}  # Store lines in a set
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")

    # Perform O(1) set lookup
    found = search_string in hash_file_cache[file_path]

    execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"

def search_grep(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using Linux 'grep' command.
    Uses caching when REREAD_ON_QUERY is False.

    :param file_path: Path to the file.
    :param search_string: The exact string to search for.
    :param REREAD_ON_QUERY: Determines whether to reload the file each time.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global grep_file_cache
    start_time = time.perf_counter()

    # ✅ Use cached data if `REREAD_ON_QUERY` is False
    if not REREAD_ON_QUERY:
        if file_path not in grep_file_cache:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    grep_file_cache[file_path] = {line.strip() for line in file}  # Cache the file as a set
            except Exception as e:
                raise RuntimeError(f"Error reading file '{file_path}': {e}")

        found = search_string in grep_file_cache[file_path]  # O(1) lookup

    else:
        try:
            # ✅ Use `grep -Fx` for exact line match (fast!)
            grep_command = f"grep -Fx '{search_string}' {file_path}"

            # ✅ Run grep in a subprocess
            result = subprocess.run(grep_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            found = result.returncode == 0  # `grep` return code 0 means match found

        except Exception as e:
            raise RuntimeError(f"Error executing grep command: {e}")

    execution_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"

def log_search( search_query: str, execution_time: float, found: bool):
    """
    Logs the search details including the query, IP, execution time, and timestamp.

    :param client_address: The IP and port of the client.
    :param search_query: The search query.
    :param execution_time: The time taken to execute the search.
    :param found: Boolean indicating if the string was found.
    """
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    result = "STRING EXISTS" if found else "STRING NOT FOUND"
    log_message = (f"DEBUG: {timestamp} | Query: '{search_query}' "
                   f"| Result: {result} | Execution Time: {execution_time:.3f}ms")
    print(log_message)  # Print to console (TCP output)
    with open("logs/search.log", "a") as log_file:
        log_file.write(log_message + "\n")
        
        
#########

from typing import Dict, Set
import time

# Cache for Boyer-Moore search
bm_file_cache: Dict[str, Set[str]] = {}

def build_bad_character_table(pattern: str) -> Dict[str, int]:
    """
    Preprocess the pattern to build the bad character table for Boyer-Moore algorithm.

    :param pattern: The search pattern.
    :return: A dictionary mapping each character in the pattern to its last occurrence index.
    """
    table = {}
    length = len(pattern)
    for i in range(length - 1):  # Last character is not included
        table[pattern[i]] = length - 1 - i
    return table

def boyer_moore_search(text: str, pattern: str) -> bool:
    """
    Searches for an exact match of 'pattern' in 'text' using Boyer-Moore algorithm.

    :param text: The text to search in.
    :param pattern: The search pattern.
    :return: True if the pattern is found, otherwise False.
    """
    m = len(pattern)
    n = len(text)

    if m == 0:
        return False  # Empty pattern is invalid

    bad_char_table = build_bad_character_table(pattern)
    i = 0  # Index in text

    while i <= n - m:
        j = m - 1  # Start from the end of the pattern
        while j >= 0 and pattern[j] == text[i + j]:
            j -= 1

        if j < 0:
            return True  # Match found

        # Move the pattern forward based on the bad character heuristic
        shift = bad_char_table.get(text[i + m - 1], m)  # Default shift is full pattern length
        i += shift

    return False

def search_boyer_moore(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using the Boyer-Moore algorithm.
    Uses caching when REREAD_ON_QUERY is False.

    :param file_path: Path to the file.
    :param search_string: The exact string to search for.
    :param REREAD_ON_QUERY: Determines whether to reload the file each time.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global bm_file_cache
    start_time = time.perf_counter()

    # ✅ Cache the file if REREAD_ON_QUERY is False
    if not REREAD_ON_QUERY:
        if file_path not in bm_file_cache:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    bm_file_cache[file_path] = {line.strip() for line in file}
            except Exception as e:
                raise RuntimeError(f"Error reading file '{file_path}': {e}")

        found = search_string in bm_file_cache[file_path]  # O(1) lookup

    else:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                for line in file:
                    if boyer_moore_search(line.strip(), search_string):
                        found = True
                        break
                else:
                    found = False
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")

    execution_time = (time.perf_counter() - start_time) * 1000
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"


def search_aho_corasick(file_path: str, search_string: str, REREAD_ON_QUERY: bool) -> str:
    """
    Searches for an exact match using the Aho-Corasick algorithm.
    Uses caching when REREAD_ON_QUERY is False.

    :param file_path: Path to the file.
    :param search_string: The exact string to search for.
    :param REREAD_ON_QUERY: Determines whether to reload the file each time.
    :return: "STRING EXISTS" if found, otherwise "STRING NOT FOUND".
    """
    global ac_file_cache
    start_time = time.perf_counter()

    # ✅ Cache the file if REREAD_ON_QUERY is False
    if not REREAD_ON_QUERY:
        if file_path not in ac_file_cache:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    ac_file_cache[file_path] = {line.strip() for line in file}
            except Exception as e:
                raise RuntimeError(f"Error reading file '{file_path}': {e}")

        found = search_string in ac_file_cache[file_path]  # O(1) lookup

    else:
        try:
            automaton = Automaton()
            automaton.add_word(search_string, search_string)
            automaton.make_automaton()

            with open(file_path, "r", encoding="utf-8") as file:
                for line in file:
                    for _, found_word in automaton.iter(line.strip()):
                        if found_word == search_string:
                            found = True
                            break
                else:
                    found = False
        except Exception as e:
            raise RuntimeError(f"Error reading file '{file_path}': {e}")

    execution_time = (time.perf_counter() - start_time) * 1000
    log_search(search_string, execution_time, found)
    return "STRING EXISTS" if found else "STRING NOT FOUND"


