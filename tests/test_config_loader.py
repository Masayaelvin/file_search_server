from file_search_server.src import config_loader
import pytest
import os
import sys

# Ensure that src/ is always in the Python path
sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "../src")))

# Sample configuration file for testing
TEST_CONFIG_FILE = "tests/test_server_config.ini"


@pytest.fixture
def create_test_config():
    """
    Creates a temporary test configuration
    file with a valid [Server] section.
    """
    # Ensure the tests directory exists
    os.makedirs(os.path.dirname(TEST_CONFIG_FILE), exist_ok=True)

    with open(TEST_CONFIG_FILE, "w") as f:
        f.write("[Server]\n")
        f.write("port=5050\n")
        f.write("linuxpath=/home/user/testfile.txt\n")
        f.write("REREAD_ON_QUERY=True\n")
        f.write("enable_ssl=False\n")
        f.write("ssl_cert=security/server.crt\n")
        f.write("ssl_key=security/server.key\n")
    yield
    # Cleanup after test
    if os.path.exists(TEST_CONFIG_FILE):
        os.remove(TEST_CONFIG_FILE)


def test_load_config_creates_default_file():
    """
    Test if load_config creates a default
    config file if it is missing.
    """
    missing_config = "tests/missing_config.ini"

    # Ensure the file does not exist before running the test
    if os.path.exists(missing_config):
        os.remove(missing_config)

    # This should create a default config
    config = config_loader.load_config(missing_config)

    assert os.path.exists(
        missing_config), "Default configuration file was not created."

    with open(missing_config, "r") as f:
        content = f.read()
        assert "[Server]" in content, \
            "Default config is missing [Server] section."
        assert "port =" in content, "Default config is missing port setting."

    # Cleanup after test
    if os.path.exists(missing_config):
        os.remove(missing_config)


def test_get_linux_path(create_test_config):
    """
    Test if the file path is correctly
    extracted from the configuration file.
    """
    file_path = config_loader.get_linux_path(TEST_CONFIG_FILE)
    assert file_path == "/home/user/testfile.txt", \
        f"Expected '/home/user/testfile.txt', got '{file_path}'"


def test_get_linux_path_missing():
    """
    Test if an error is raised when
    the linuxpath entry is missing.
    """
    with open(TEST_CONFIG_FILE, "w") as f:
        f.write("[Server]\nport=5050\n")  # No linuxpath

    with pytest.raises(
            RuntimeError,
            match=("Error reading configuration file: "
                   "Missing 'linuxpath' entry in configuration file.")):
        config_loader.get_linux_path(TEST_CONFIG_FILE)


def test_load_config_empty_file():
    """
    Test if an error is raised when the configuration file is empty.
    """
    with open(TEST_CONFIG_FILE, "w") as f:
        f.write("")  # Empty config file

    with pytest.raises(
            FileNotFoundError,
            match=(f"Configuration file '{TEST_CONFIG_FILE}' "
                   "is empty or invalid.")):
        config_loader.load_config(TEST_CONFIG_FILE)


def test_get_linux_path_invalid():
    """
    Test if an error is raised when
    the configuration file does not exist.
    """
    non_existent_file = "non_existent_file.ini"
    with pytest.raises(
        FileNotFoundError,
        match="No such file or directory"
    ):
        config_loader.get_linux_path(non_existent_file)


def test_get_reread_on_query(create_test_config):
    """
    Test if the REREAD_ON_QUERY setting is correctly extracted.
    """
    reread_on_query = config_loader.get_reread_on_query(TEST_CONFIG_FILE)
    assert reread_on_query is True, \
        f"Expected REREAD_ON_QUERY=True, got {reread_on_query}"


def test_get_ssl_settings(create_test_config):
    """
    Test if SSL settings are correctly extracted.
    """
    enable_ssl, ssl_cert, ssl_key = config_loader.get_ssl_settings(
        TEST_CONFIG_FILE)
    assert enable_ssl is False, f"Expected enable_ssl=False, got {enable_ssl}"
    assert ssl_cert == "security/server.crt", \
        f"Expected ssl_cert='security/server.crt', got '{ssl_cert}'"
    assert ssl_key == "security/server.key", \
        f"Expected ssl_key='security/server.key', got '{ssl_key}'"


def test_get_ssl_settings_missing_cert_key():
    """
    Test if an error is raised when SSL is enabled
    but the certificate or key path is missing.
    """
    with open(TEST_CONFIG_FILE, "w") as f:
        f.write("[Server]\n")
        f.write("enable_ssl=True\n")  # SSL enabled but no cert/key paths

    with pytest.raises(
        RuntimeError,
        match=(
            "Error reading SSL settings from configuration file: "
            "SSL is enabled but SSL certificate or key path is missing."
        )
    ):
        config_loader.get_ssl_settings(TEST_CONFIG_FILE)
