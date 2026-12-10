import socket
import threading
import time

# Server configuration
SERVER_HOST = "127.0.0.1"  # Change if running on a different machine
SERVER_PORT = 44445
NUM_CLIENTS = 50  # Number of simultaneous connections
MESSAGE = "Hello, Server!"

def client_task(client_id: int):
    """
    Simulates a client sending a message to the server.

    :param client_id: Unique identifier for the client.
    """
    try:
        start_time = time.time()  # Track start time
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.connect((SERVER_HOST, SERVER_PORT))
            client_socket.sendall(MESSAGE.encode("utf-8"))
            
            response = client_socket.recv(1024).decode("utf-8")
            elapsed_time = time.time() - start_time  # Calculate response time

            print(f"[Client {client_id}] Server Response: {response.strip()} (Time: {elapsed_time:.4f} sec)")

    except Exception as e:
        print(f"[Client {client_id}] Error: {e}")

def main():
    """
    Creates multiple client threads to test concurrent connections to the server.
    """
    threads = []

    print(f"Starting {NUM_CLIENTS} clients...")

    for i in range(NUM_CLIENTS):
        thread = threading.Thread(target=client_task, args=(i,))
        threads.append(thread)
        thread.start()

    # Wait for all threads to complete
    for thread in threads:
        thread.join()

    print("All clients finished.")

if __name__ == "__main__":
    main()

