import configparser
import os
from typing import Tuple


def get_config_path() -> str:
    """
    Returns the absolute path to the config directory
    and server_config.ini file.The config directory is
    created in the same directory as the logs (src/config).
    """
    # Get the absolute path to the src directory
    src_dir = os.path.abspath(os.path.dirname(__file__))

    # Define the config directory and file path
    config_dir = os.path.join(src_dir, "config")
    config_file = os.path.join(config_dir, "server_config.ini")
    return config_file


def load_config(file_path: str) -> configparser.ConfigParser:
    """
    Loads configuration from the given INI file.
    If the file is missing, it creates a default one.

    :param file_path: Path to the configuration file.
    :return: A ConfigParser object containing the configuration settings.
    """
    config = configparser.ConfigParser()

    if not os.path.exists(file_path):
        # Create the config directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        # Create default config file
        config["Server"] = {
            "port": "44445",
            "REREAD_ON_QUERY": "True",
            "enable_ssl": "False",
            "ssl_cert": "security/server.crt",
            "ssl_key": "security/server.key",
            "linuxpath": "/path/to/your/linux/files"  # Default Linux path
        }
        with open(file_path, "w") as f:
            config.write(f)
        print(f"Created default configuration: {file_path}")

    config.read(file_path)

    if not config.sections():
        raise FileNotFoundError(
            f"Configuration file '{file_path}' is empty or invalid.")

    return config


def get_linux_path(config_file: str) -> str:
    """
    Extracts the linuxpath from the configuration file.

    :param config_file: Path to the configuration file.
    :return: Extracted file path.
    """
    config = load_config(config_file)

    try:
        if "Server" not in config:
            raise ValueError("Missing [Server] section in configuration file.")

        linuxpath = config.get("Server", "linuxpath", fallback="")
        if not linuxpath:
            raise ValueError(
                "Missing 'linuxpath' entry in configuration file.")

        return linuxpath

    except Exception as e:
        raise RuntimeError(f"Error reading configuration file: {e}")


def get_reread_on_query(config_file: str) -> bool:
    """
    Extracts the REREAD_ON_QUERY setting from the configuration file.

    :param config_file: Path to the configuration file.
    :return: Boolean value (True or False).
    """
    config = load_config(config_file)

    try:
        if "Server" not in config:
            raise ValueError(
                "Missing [Server] section in \\configuration file.")

        reread_setting = config.get(
            "Server",
            "REREAD_ON_QUERY",
            fallback="True").strip().lower()
        return reread_setting == "true"  # Convert to boolean

    except Exception as e:
        raise RuntimeError(f"Error reading configuration file: {e}")


def get_ssl_settings(config_file: str) -> Tuple[bool, str, str]:
    """
    Extracts SSL settings from the configuration file.

    :param config_file: Path to the configuration file.
    :return: A tuple (enable_ssl, ssl_cert, ssl_key).
    """
    config = load_config(config_file)

    try:
        if "Server" not in config:
            raise ValueError("Missing [Server] section in configuration file.")

        enable_ssl = config.getboolean("Server", "enable_ssl", fallback=False)
        ssl_cert = config.get("Server", "ssl_cert", fallback="")
        ssl_key = config.get("Server", "ssl_key", fallback="")

        if enable_ssl and (not ssl_cert or not ssl_key):
            raise ValueError(
                "SSL is enabled but SSL certificate or key path is missing.")

        return enable_ssl, ssl_cert, ssl_key

    except Exception as e:
        raise RuntimeError(
            f"Error reading SSL settings from configuration file: {e}")
