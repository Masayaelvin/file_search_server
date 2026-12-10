from config_loader import get_ssl_settings  # Import function under test
import ssl
import configparser
import pytest
import os
import sys
import shutil

# Ensure that src/ is always in the Python path
sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "../src")))


# Define test paths
TEST_CONFIG_FILE = os.path.abspath("tests/test_server_config.ini")
ORIGINAL_CONFIG_FILE = os.path.abspath("src/config/server_config.ini")


@pytest.fixture
def create_test_config():
    """
     Creates a temporary test config filebased
    on the original and restores the original after tests.
     Prevents accidental loss of config data by backing up and restoring.
    """
    if not os.path.exists("tests"):
        os.makedirs("tests")  # Ensure the tests directory exists

    backup_file = None

    # Backup original config if it exists
    if os.path.exists(ORIGINAL_CONFIG_FILE):
        backup_file = ORIGINAL_CONFIG_FILE + ".backup"
        shutil.copyfile(ORIGINAL_CONFIG_FILE, backup_file)

    # Create a fresh test config file
    config = configparser.ConfigParser()
    config["Server"] = {
        "port": "5050",
        "linuxpath": "/home/user/testfile.txt",
        "REREAD_ON_QUERY": "True",
        "enable_ssl": "False",
        "ssl_cert": "security/server.crt",
        "ssl_key": "security/server.key"
    }
    with open(TEST_CONFIG_FILE, "w") as f:
        config.write(f)

    yield TEST_CONFIG_FILE  # Pass the test config file to the test

    # Restore original config if a backup exists
    if backup_file and os.path.exists(backup_file):
        shutil.move(backup_file, ORIGINAL_CONFIG_FILE)

    # Remove test config
    if os.path.exists(TEST_CONFIG_FILE):
        os.remove(TEST_CONFIG_FILE)


@pytest.mark.parametrize("enable_ssl", [True, False])
def test_ssl_settings(create_test_config, enable_ssl):
    """
     Tests SSL settings loading from the test config file.
     Ensures that enabling or disabling SSL properly updates the values.
    """
    config = configparser.ConfigParser()
    config.read(create_test_config)

    #  Modify SSL setting for testing
    config["Server"]["enable_ssl"] = str(enable_ssl)

    #  Write back the modified setting to the test config file
    with open(create_test_config, "w") as f:
        config.write(f)

    #  Fetch SSL settings
    ssl_enabled, ssl_cert, ssl_key = get_ssl_settings(create_test_config)

    #  Assertions
    assert ssl_enabled == enable_ssl, (
        f"Expected enable_ssl={enable_ssl}, but got {ssl_enabled}")

    if enable_ssl:
        assert ssl_cert.endswith("server.crt"), (
            f"Expected SSL cert to be 'server.crt', but got {ssl_cert}")
        assert ssl_key.endswith(
            "server.key"), (
                f"Expected SSL key to be 'server.key', but got {ssl_key}")
