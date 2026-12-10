import socket
import ssl
import socket
import ssl
import time
import threading

# Server configuration
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 44445
USE_SSL = True
QUERY = "99;85;25;21;93;0;70;94;"  # Example query

def send_query():
    """Send a single query to the server and measure response time."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        if USE_SSL:
            client_socket = context.wrap_socket(client_socket, server_hostname=SERVER_HOST)

        try:
            client_socket.connect((SERVER_HOST, SERVER_PORT))
            start_time = time.time()  # Start timing
            client_socket.sendall(QUERY.encode("utf-8"))
            response = client_socket.recv(1024).decode("utf-8").strip()
            end_time = time.time()  # End timing

            execution_time = (end_time - start_time) * 1000  # Convert to ms
            print(f"Response: {response} | Execution Time: {execution_time:.2f} ms")
            return execution_time

        except Exception as e:
            print(f"❌ Connection error: {e}")
            log_message = f"Error: {e}"
            with open("queries.log", "a") as log_file:
                log_file.write(log_message + "\n")
            return None

def load_test(max_qps, duration=5):
    """
    Stress tests the server by increasing the number of queries per second (QPS).
    :param max_qps: Maximum queries per second to test.
    :param duration: Time to run each QPS level (in seconds).
    """
    qps_levels = [10, 50, 100, 500, 1000, 1500,2000, 2500, 3000, 10000]  # Define different QPS levels
    results = {}

    for qps in qps_levels:
        if qps > max_qps:
            break  # Stop if max_qps is reached

        print(f"\n🔥 Testing {qps} queries per second for {duration} seconds...")

        start_time = time.time()
        end_time = start_time + duration
        query_count = 0
        execution_times = []

        while time.time() < end_time:
            threads = []
            for _ in range(qps):
                thread = threading.Thread(target=lambda: execution_times.append(send_query()))
                thread.start()
                threads.append(thread)

            for thread in threads:
                thread.join()

            query_count += qps
            time.sleep(1)  # Wait a second before sending next batch

        avg_time = sum(filter(None, execution_times)) / len(execution_times) if execution_times else None
        results[qps] = avg_time
        print(f"✅ Completed {query_count} queries | Avg Response Time: {avg_time:.2f} ms" if avg_time else "⚠️ No successful responses.")
        log_message = f"{qps} QPS | {query_count} queries | Avg Response Time: {avg_time:.2f} ms" if avg_time else f"{qps} QPS | {query_count} queries | No successful responses"        
        with open("queries.log", "a") as log_file:
            log_file.write(log_message + "\n")

    return results

def test_client(message):
    """Connects to the server and sends a message."""
    context = ssl.create_default_context()

    # Disable certificate verification (ONLY for self-signed certs)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        if USE_SSL:
            client_socket = context.wrap_socket(
                client_socket, server_hostname=SERVER_HOST)

        try:
            client_socket.connect((SERVER_HOST, SERVER_PORT))
            client_socket.sendall(message.encode("utf-8"))
            response = client_socket.recv(1024).decode("utf-8").strip()
            print(f"Server Response: {response}")
        except ssl.SSLError as e:
            print(f"❌ SSL Error: {e}")
        except Exception as e:
            print(f"❌ Connection error change ssl mode: {e}")


if __name__ == "__main__":
    test_client("99;85;25;21;93;0;70;94;")
    # load_test(max_qps=1200)
