import os
import pytest
import sys

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(
    os.path.dirname(__file__), "../src")))

from file_search import (search_string_in_file,
                         file_cache, file_load_counter)

# Path to the test data file
TEST_FILE_PATH = "tests/test_data.txt"

# Helper function to generate unique client addresses


def get_client_address(port_offset=0):
    """Generates a unique client address for each test."""
    return ("127.0.0.1", 50000 + port_offset)


@pytest.fixture
def create_test_file():
    """Creates a temporary test file with sample data."""
    with open(TEST_FILE_PATH, "w") as f:
        f.write("Hello, world!\n")
        f.write("Python is great.\n")
        f.write("ChatGPT is amazing!\n")
    yield
    os.remove(TEST_FILE_PATH)  # Cleanup after test


@pytest.mark.parametrize("reread_on_query", [True, False])
def test_search_string_exists(create_test_file, reread_on_query):
    """
    Test if the function correctly finds an
    existing string in both modes.
    """
    result = search_string_in_file(
        TEST_FILE_PATH,
        "Python is great.",
        reread_on_query,
        client_address=get_client_address(1))
    assert result == "STRING EXISTS"


@pytest.mark.parametrize("reread_on_query", [True, False])
def test_search_string_not_found(create_test_file, reread_on_query):
    """
    Test if the function correctly handles a missing
    string in both modes.
    """
    result = search_string_in_file(
        TEST_FILE_PATH,
        "Nonexistent line",
        reread_on_query,
        client_address=get_client_address(2))
    assert result == "STRING NOT FOUND"


@pytest.mark.parametrize("reread_on_query", [True, False])
def test_search_empty_file(reread_on_query):
    """
    Test if searching an empty file returns
    'STRING NOT FOUND' in both modes.
    """
    with open(TEST_FILE_PATH, "w") as f:
        f.write("")  # Create an empty file

    result = search_string_in_file(
        TEST_FILE_PATH,
        "Hello",
        reread_on_query,
        client_address=get_client_address(3))
    assert result == "STRING NOT FOUND"


@pytest.mark.parametrize("reread_on_query", [True, False])
def test_search_file_not_found(reread_on_query):
    """Test if function raises FileNotFoundError when file is missing."""
    with pytest.raises(FileNotFoundError,
                       match="File 'missing_file.txt' not found."):
        search_string_in_file(
            "missing_file.txt",
            "Hello",
            reread_on_query,
            client_address=get_client_address(4))


def test_file_cache(create_test_file):
    """Test that caching works when REREAD_ON_QUERY=False."""
    global file_cache, file_load_counter
    file_cache.clear()  # Clear cache before test
    file_load_counter.clear()  # Reset load counter

    assert TEST_FILE_PATH not in file_cache  # Cache should be empty
    # File should not be loaded yet
    assert file_load_counter.get(TEST_FILE_PATH, 0) == 0

    search_string_in_file(
        TEST_FILE_PATH,
        "Hello, world!",
        False,
        client_address=get_client_address(5))
    assert TEST_FILE_PATH in file_cache  # File should now be cached
    assert file_load_counter[TEST_FILE_PATH] == 1  # File loaded once

    search_string_in_file(
        TEST_FILE_PATH,
        "ChatGPT is amazing!",
        False,
        client_address=get_client_address(6))
    assert file_load_counter[TEST_FILE_PATH] == 1  # File should NOT reload


@pytest.mark.parametrize("reread_on_query", [True, False])
def test_search_string_modes(create_test_file, reread_on_query):
    """Test search function in both REREAD_ON_QUERY modes."""
    result = search_string_in_file(
        TEST_FILE_PATH,
        "Python is great.",
        reread_on_query,
        client_address=get_client_address(7))
    assert result == "STRING EXISTS"

    result = search_string_in_file(
        TEST_FILE_PATH,
        "Nonexistent line",
        reread_on_query,
        client_address=get_client_address(8))
    assert result == "STRING NOT FOUND"


def test_file_reloading(create_test_file):
    """
    Test that the file is reloaded every time
    when REREAD_ON_QUERY=True.
    """
    global file_load_counter
    file_load_counter.clear()  # Reset load counter

    # File should not be loaded yet
    assert file_load_counter.get(TEST_FILE_PATH, 0) == 0

    search_string_in_file(
        TEST_FILE_PATH,
        "Hello, world!",
        True,
        client_address=get_client_address(9))
    assert file_load_counter[TEST_FILE_PATH] == 1  # File loaded once

    search_string_in_file(
        TEST_FILE_PATH,
        "ChatGPT is amazing!",
        True,
        client_address=get_client_address(10))
    assert file_load_counter[TEST_FILE_PATH] == 2  # File loaded again
