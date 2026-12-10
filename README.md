# File Search Server

A small, multithreaded TCP server that checks whether a query appears in a
configured text file. It is designed for quick exact-match lookups over a
local data file, using a memory-mapped file for searching.

This is a raw TCP service, not an HTTP API. A client sends one UTF-8 query per
connection and receives one of two responses:

- `STRING EXISTS`
- `STRING NOT FOUND`

Queries are case-sensitive. The current memory-mapped search expects the query
to match a line followed by a Unix newline (`\n`).

## How it works

1. On startup, the server reads `src/config/server_config.ini`. If that file
   does not exist, the server creates it with default settings.
2. The server binds to `0.0.0.0` on the configured port (default `44445`) and
   waits for TCP connections. If TLS is enabled, it loads the configured
   certificate and private key.
3. Each connection is handled by a worker from a thread pool. The server reads
   up to 1,024 bytes as the query, decodes them as UTF-8, and searches the
   configured data file.
4. The server sends the matching result, closes the connection, and writes
   request and search details to its logs.

## Requirements

- Python 3
- Packages listed in `requirements.txt`

## Set up

From the project root, create and activate a virtual environment, then install
the dependencies:

```shell
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```shell
source .venv/bin/activate
```

Then install the packages:

```shell
python -m pip install -r requirements.txt
```

## Configure and start the server

Open `src/config/server_config.ini` and set the values for your machine. The
repository's current config contains machine-specific absolute paths; replace
them with paths that exist in your checkout. Paths below are relative to the
project root when you start the server there.

For example:

```ini
[Server]
port = 44445
reread_on_query = True
enable_ssl = True
ssl_cert = src/security/server.crt
ssl_key = src/security/server.key
linuxpath = search_data/200.txt
```

Configuration options:

| Option | Purpose |
| --- | --- |
| `port` | TCP port to listen on. Defaults to `44445`. |
| `linuxpath` | Path to the text file to search. Set this to a file that exists and contains data. |
| `reread_on_query` | When `True`, the server opens/maps the file for each query. When `False`, it reuses a memory map. |
| `enable_ssl` | Enables TLS when `True`; clients must then connect over TLS. |
| `ssl_cert` | TLS certificate path, required when TLS is enabled. |
| `ssl_key` | TLS private-key path, required when TLS is enabled. |

The certificate and key in `src/security` are for local testing. If you use
different certificate files, update both paths. To run without TLS, set
`enable_ssl = False`; clients must also use a plain TCP connection.

Start the server from the project root:

```shell
python src/server.py
```

It listens on all network interfaces, not only localhost. Restrict access with
your firewall if the server should only be reachable locally or by selected
clients. TLS encrypts traffic but this server does not implement client
authentication.

## Send a query

With the example configuration above, this Python snippet connects using the
configured local certificate and searches for one line:

```python
import socket
import ssl

host = "127.0.0.1"
port = 44445
query = "99;85;25;21;93;0;70;94;"

tls = ssl.create_default_context(cafile="src/security/server.crt")
with socket.create_connection((host, port)) as raw_socket:
    with tls.wrap_socket(raw_socket, server_hostname="localhost") as client:
        client.sendall(query.encode("utf-8"))
        print(client.recv(1024).decode("utf-8"))
```

The example assumes the certificate is valid for `localhost` and that the
paths and port match your config. If TLS is disabled, connect with
`socket.create_connection((host, port))` directly instead of wrapping the
socket with TLS.

The repository also includes `client.py`, a basic client and load-test helper.
It disables certificate verification, so use it only for local testing with a
trusted network; do not copy that TLS setting into a production client.

## Logs

- `src/logs/server.log` records server startup, connections, and errors.
- `src/logs/search.log` records each query, its result, and search duration.

## Run tests

Install the requirements, then run:

```shell
python -m pytest
```

## Optional Linux service setup

`setup.py` provides a Linux SysV init service installer. It requires root
privileges, installs dependencies globally, and generates a self-signed
certificate if one is not already present. Review the script and its paths
before running it; it is not needed to run the server manually.
