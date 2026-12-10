import os
import shutil
import subprocess
import sys
from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from datetime import datetime, timedelta

# Constants
SERVICE_NAME = "file_search_server"
SERVICE_FILE = f"/etc/init.d/{SERVICE_NAME}"
PROJECT_DIR = os.path.abspath(os.path.dirname(__file__))
PYTHON_EXEC = shutil.which("python3") or "/usr/bin/python3"
SECURITY_DIR = os.path.join(PROJECT_DIR, "src", "security")
SSL_CERT = os.path.join(SECURITY_DIR, "server.crt")
SSL_KEY = os.path.join(SECURITY_DIR, "server.key")

# Service script template
SERVICE_SCRIPT = f"""#!/bin/bash
### BEGIN INIT INFO
# Provides:          {SERVICE_NAME}
# Required-Start:    $remote_fs $syslog
# Required-Stop:     $remote_fs $syslog
# Default-Start:     2 3 4 5
# Default-Stop:      0 1 6
# Short-Description: File Search Server Daemon
# Description:       Starts the TCP File Search Server as a background service
### END INIT INFO

DAEMON="{PYTHON_EXEC} {os.path.join(PROJECT_DIR, 'src', 'server.py')}"
PIDFILE="/var/run/{SERVICE_NAME}.pid"

start() {{
    echo "Starting {SERVICE_NAME}..."
    $DAEMON &
    echo "$!" > $PIDFILE
    echo "{SERVICE_NAME} started."
}}

stop() {{
    echo "Stopping {SERVICE_NAME}..."
    if [ -f $PIDFILE ]; then
        kill -9 $(cat $PIDFILE)
        rm $PIDFILE
        echo "{SERVICE_NAME} stopped."
    else
        echo "{SERVICE_NAME} is not running."
    fi
}}

status() {{
    if [ -f $PIDFILE ]; then
        PID=$(cat $PIDFILE)
        if ps -p $PID > /dev/null; then
            echo "{SERVICE_NAME} is running (PID: $PID)."
        else
            echo "{SERVICE_NAME} is not running (stale PID file)."
        fi
    else
        echo "{SERVICE_NAME} is not running."
    fi
}}

case "$1" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        stop
        start
        ;;
    status)
        status
        ;;
    *)
        echo "Usage: $0 {{start|stop|restart|status}}"
        exit 1
        ;;
esac
"""


def generate_self_signed_cert():
    """Generate a self-signed SSL certificate and key."""
    # Create the security directory if it doesn't exist
    os.makedirs(SECURITY_DIR, exist_ok=True)

    # Check if the certificate and key already exist
    if os.path.exists(SSL_CERT) and os.path.exists(SSL_KEY):
        print("SSL certificate and key already exist. Skipping generation.")
        return

    print("Generating self-signed SSL certificate and key...")

    # Generate a private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    # Generate a self-signed certificate
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "California"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "San Francisco"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "My Company"),
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    ])

    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.utcnow())
        .not_valid_after(datetime.utcnow() + timedelta(days=365))
        .add_extension(
            x509.SubjectAlternativeName([x509.DNSName("localhost")]),
            critical=False,
        )
        .sign(private_key, hashes.SHA256(), default_backend())
    )

    # Write the private key to a file
    with open(SSL_KEY, "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ))

    # Write the certificate to a file
    with open(SSL_CERT, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))

    print(f"SSL certificate and key generated at {SECURITY_DIR}.")


def install_dependencies():
    """Install dependencies globally from requirements.txt."""
    requirements_file = os.path.join(PROJECT_DIR, "requirements.txt")
    if not os.path.exists(requirements_file):
        print(f"Error: {requirements_file} not found.")
        sys.exit(1)

    print("Installing dependencies globally...")
    subprocess.run([PYTHON_EXEC, "-m", "pip", "install",
                   "-r", requirements_file], check=True)
    print("Dependencies installed globally.")


def create_service_script():
    """Create the sysvinit service script."""
    if os.path.exists(SERVICE_FILE):
        print(
            f"Service file {SERVICE_FILE} already exists. Skipping creation.")
        return

    print(f"Creating service file at {SERVICE_FILE}...")
    with open(SERVICE_FILE, "w") as f:
        f.write(SERVICE_SCRIPT)
    os.chmod(SERVICE_FILE, 0o755)  # Make the script executable
    print(f"Service file created at {SERVICE_FILE}.")

    # Enable the service to start on boot
    subprocess.run(["update-rc.d", SERVICE_NAME, "defaults"], check=True)
    print(f"Service {SERVICE_NAME} enabled to start on boot.")


def main():
    """Main function to set up the server as a daemon."""
    if os.geteuid() != 0:
        print("Error: This script must be run as root.")
        sys.exit(1)

    # Generate SSL certificate and key
    generate_self_signed_cert()

    # Install dependencies
    install_dependencies()

    # Create the service script
    create_service_script()

    print(f"Setup complete. You can manage \
          the service with the following commands: ")
    print(f"  sudo service {SERVICE_NAME} start")
    print(f"  sudo service {SERVICE_NAME} stop")
    print(f"  sudo service {SERVICE_NAME} restart")
    print(f"  sudo service {SERVICE_NAME} status")


if __name__ == "__main__":
    main()
