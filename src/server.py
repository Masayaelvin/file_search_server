import sys
import os
import ssl
import socket
import threading
import logging
import concurrent.futures
from typing import Tuple
import config_loader
import file_search

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Ensure logs directory exists
LOG_DIR = os.path.join(
    os.path.dirname(
        os.path.abspath(__file__)),
    "logs")  # Absolute path to logs directory
LOG_FILE = os.path.join(LOG_DIR, "server.log")
# Create logs directory if it does not exist
os.makedirs(LOG_DIR, exist_ok=True)

# Configure logging
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Load file path from configuration
CONFIG_FILE = config_loader.get_config_path()
try:
    FILE_PATH = config_loader.get_linux_path(CONFIG_FILE)
    logging.info(f"File path loaded from config: {FILE_PATH}")

    ENABLE_SSL, SSL_CERT, SSL_KEY = config_loader.get_ssl_settings(CONFIG_FILE)
    logging.info(f"SSL Enabled: {ENABLE_SSL}")
    REREAD_ON_QUERY = config_loader.get_reread_on_query(CONFIG_FILE)
    logging.info(f"File path: {FILE_PATH}, REREAD_ON_QUERY: {REREAD_ON_QUERY}")

except Exception as e:
    logging.error(f"Error loading file path: {e}")
    FILE_PATH = None  # Set to None if the file path fails to load
    ENABLE_SSL = False  # Default SSL to False
    SSL_CERT = SSL_KEY = None  # Set to None if the SSL settings fail to load


class TCPServer:
    """
    A multithreaded TCP server that listens for incoming connections
    and responds to client messages.
    """

    def __init__(
            self,
            host: str = "0.0.0.0",
            port: int = 44445,
            max_connections: int = 100,
            max_workers: int = 50):
        """
        Initializes the server.
        :param host: The IP address to bind to.
        :param port: The port to listen on.
        :param max_connections: Maximum concurrent connections allowed.
        :param max_workers: Maximum number of worker threads.
        """
        self.host = host
        self.port = port
        self.max_connections = max_connections
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(
            socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.thread_pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=max_workers)  # ✅ Use thread pool

    def start(self):
        """
        Starts the TCP server and begins accepting connections.
        """
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(self.max_connections)
            print(
                f"✅ Server started on {self.host}:{self.port},\
                    SSL: {ENABLE_SSL}")
            logging.info(
                f"✅ Server started on {self.host}:{self.port},\
                    SSL: {ENABLE_SSL}")

            if ENABLE_SSL:
                try:
                    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                    context.load_cert_chain(certfile=SSL_CERT, keyfile=SSL_KEY)
                    self.server_socket = context.wrap_socket(
                        self.server_socket, server_side=True)
                    logging.info("✅ SSL Encryption Enabled")
                    print("✅ SSL Encryption Enabled")
                except Exception as e:
                    logging.error(f"❌ SSL setup failed: {e}")
                    print(f"❌ SSL setup failed: {e}")
                    return  # Exit if SSL setup fails

            while True:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    print(f"New connection from {client_address}")
                    logging.info(f"New connection from {client_address}")

                    # ✅ Use thread pool instead of spawning unlimited threads
                    self.thread_pool.submit(
                        self.handle_client, client_socket, client_address)

                except Exception as e:
                    logging.error(f"⚠️ Server accept() failed: {e}")
                    print(f"⚠️ Server accept() failed: {e}")

        except OSError as os_error:
            logging.error(f"❌ Server socket error: {os_error}")
            print(f"❌ Server socket error: {os_error}")
        except Exception as e:
            logging.error(f"❌ Unexpected server crash: {e}")
            print(f"❌ Unexpected server crash: {e}")

    def handle_client(self, client_socket: socket.socket,
                      client_address: Tuple[str, int]):
        """
        Handles communication with a connected client.

        :param client_socket: The socket object for communication.
        :param client_address: The address of the connected client.
        """
        try:
            client_socket.settimeout(5)  # Set a timeout for the client socket

            # Check SSL mismatch (client uses SSL when server doesn't or vice
            # versa)
            if ENABLE_SSL:
                if not isinstance(client_socket, ssl.SSLSocket):
                    error_message = "SSL Required"
                    logging.warning(
                        f"{client_address} attempted non-SSL "
                        "connection to an SSL server."
                    )
                    client_socket.sendall(error_message.encode("utf-8"))
                    client_socket.close()  # Close the connection
                    return

            # Receive data from the client
            data = client_socket.recv(1024).strip(b'\x00')  # Strip null bytes

            if not data:
                client_socket.sendall("STRING NOT FOUND".encode("utf-8"))
                return

            search_string = data.decode("utf-8").strip()
            logging.info(f"Received from {client_address}: {search_string}")

            # Perform search
            if FILE_PATH:
                response = file_search.search_mmap(
                    FILE_PATH, search_string, REREAD_ON_QUERY, client_address)
            else:
                response = "STRING NOT FOUND"

            client_socket.sendall(response.encode("utf-8"))
            logging.info(f"Sent to {client_address}: {response.strip()}")

        except ssl.SSLError:
            error_message = "SSL Mismatch"
            logging.error(
                f"SSL Error with client {client_address}: {error_message}")
            client_socket.sendall(error_message.encode("utf-8"))

        except Exception as e:
            logging.error(f"⚠️ Error handling client {client_address}: {e}")
        finally:
            client_socket.close()
            print(f"Closed connection to {client_address}")
            logging.info(f"Closed connection to {client_address}")


def main():
    """
    Main function to load configuration and start the server.
    """
    config = config_loader.load_config(CONFIG_FILE)
    port = int(config.get("Server", "port", fallback="44445"))

    server = TCPServer(port=port)
    server.start()


if __name__ == "__main__":
    main()
