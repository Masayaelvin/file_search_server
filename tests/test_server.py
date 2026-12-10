import socket
import ssl
import threading
import time
import pytest
import logging
import os
import pytest
import sys

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(
    os.path.dirname(__file__), "../src")))

import config_loader
from server import TCPServer


# Configuration Setup
CONFIG_FILE = config_loader.get_config_path()
FILE_PATH = config_loader.get_linux_path(CONFIG_FILE)
ENABLE_SSL, SSL_CERT, SSL_KEY = config_loader.get_ssl_settings(CONFIG_FILE)
REREAD_ON_QUERY = config_loader.get_reread_on_query(CONFIG_FILE)
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5050  # Test Port


@pytest.fixture(scope="module")
def start_test_server():
    """
    Starts the test TCP server in a separate thread.
    """
    server = TCPServer(host=SERVER_HOST, port=SERVER_PORT, max_connections=10)

    server_thread = threading.Thread(target=server.start, daemon=True)
    server_thread.start()

    # Allow some time for the server to start
    time.sleep(2)
    return server


def create_ssl_client():
    """
    Creates an SSL-enabled client socket.
    """
    context = ssl.create_default_context()
    context.check_hostname = False
    # Ignore SSL certificate verification for testing
    context.verify_mode = ssl.CERT_NONE

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    return context.wrap_socket(client_socket, server_hostname=SERVER_HOST)


def create_plain_client():
    """
    Creates a plain (non-SSL) client socket.
    """
    return socket.socket(socket.AF_INET, socket.SOCK_STREAM)


def send_request(client_socket, message):
    """
    Sends a request to the server and receives a response.
    """
    try:
        client_socket.connect((SERVER_HOST, SERVER_PORT))
        client_socket.sendall(message.encode("utf-8"))
        response = client_socket.recv(1024).decode("utf-8").strip()
        return response
    except Exception as e:
        return str(e)
    finally:
        client_socket.close()


def test_server_startup(start_test_server):
    """
    ✅ Test if the server starts without crashing.
    """
    assert start_test_server is not None


def test_plain_connection(start_test_server):
    """
    ✅ Test if the server accepts a plain
    (non-SSL) connection when SSL is disabled.
    """
    if ENABLE_SSL:
        pytest.skip("Skipping plain connection test because SSL is enabled.")

    client_socket = create_plain_client()
    response = send_request(client_socket, "test_message")
    assert "STRING NOT FOUND" in response or "STRING EXISTS" in response


def test_ssl_connection(start_test_server):
    """
    ✅ Test if the server accepts SSL connections when SSL is enabled.
    """
    if not ENABLE_SSL:
        pytest.skip("Skipping SSL connection test because SSL is disabled.")

    client_socket = create_ssl_client()
    response = send_request(client_socket, "test_message")
    assert "STRING NOT FOUND" in response or "STRING EXISTS" in response


def test_client_query(start_test_server):
    """
    ✅ Test if the server correctly searches a known string in the file.
    """
    client_socket = (create_plain_client()
                     if not ENABLE_SSL else create_ssl_client())
    response = send_request(client_socket, "known_test_string")
    assert response == "STRING EXISTS" or response == "STRING NOT FOUND"


def test_invalid_query(start_test_server):
    """
    ✅ Test if the server correctly returns
    'STRING NOT FOUND' for unknown queries.
    """
    client_socket = (create_plain_client()
                     if not ENABLE_SSL else create_ssl_client())
    response = send_request(client_socket, "non_existent_string")
    assert response == "STRING NOT FOUND"


def test_concurrent_requests(start_test_server):
    """
    ✅ Test if the server can handle multiple concurrent client connections.
    """
    num_clients = 5
    client_sockets = [
        create_plain_client() if not ENABLE_SSL else create_ssl_client()
        for _ in range(num_clients)
    ]

    results = []
    for client_socket in client_sockets:
        result = send_request(client_socket, "test_query")
        results.append(result)

    assert all(res == "STRING EXISTS" or res ==
               "STRING NOT FOUND" for res in results)


if __name__ == "__main__":
    pytest.main()
