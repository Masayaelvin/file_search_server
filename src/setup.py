import os
import shutil
import subprocess

# Service details
SERVICE_NAME = "file_search_server"
SERVICE_FILE = f"/etc/init.d/{SERVICE_NAME}"
PROJECT_DIR = os.path.abspath(os.path.dirname(__file__))  # This now points to `src/`
PYTHON_EXEC = shutil.which("python3") or "/usr/bin/python3"

# Ensure logs directory exists
LOG_DIR = os.path.join(PROJECT_DIR, "../logs")  # Adjusted to store logs outside `src/`
os.makedirs(LOG_DIR, exist_ok=True)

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

DAEMON="{PYTHON_EXEC} {PROJECT_DIR}/server.py"
PIDFILE="/var/run/{SERVICE_NAME}.pid"

case "$1" in
    start)
        echo "Starting {SERVICE_NAME}..."
        nohup $DAEMON > /dev/null 2>&1 &
        echo $! > $PIDFILE
        echo "{SERVICE_NAME} started."
        ;;
    stop)
        echo "Stopping {SERVICE_NAME}..."
        if [ -f $PIDFILE ]; then
            kill $(cat $PIDFILE)
            rm -f $PIDFILE
            echo "{SERVICE_NAME} stopped."
        else
            echo "{SERVICE_NAME} is not running."
        fi
        ;;
    restart)
        $0 stop
        $0 start
        ;;
    status)
        if [ -f $PIDFILE ]; then
            echo "{SERVICE_NAME} is running with PID $(cat $PIDFILE)."
        else
            echo "{SERVICE_NAME} is not running."
        fi
        ;;
    *)
        echo "Usage: $0 {{start|stop|restart|status}}"
        exit 1
        ;;
esac
exit 0
"""

def main():
    print("🔹 Installing dependencies...")
    subprocess.run(["pip", "install", "-r", os.path.join(PROJECT_DIR, "requirements.txt")], check=True)

    print("🔹 Setting up the service...")
    with open(SERVICE_FILE, "w") as f:
        f.write(SERVICE_SCRIPT)

    os.chmod(SERVICE_FILE, 0o755)
    subprocess.run(["sudo", "chmod", "+x", SERVICE_FILE])
    subprocess.run(["sudo", "update-rc.d", SERVICE_NAME, "defaults"])

    print(f"✅ Service {SERVICE_NAME} installed successfully!")
    print(f"✅ You can now use: sudo service {SERVICE_NAME} start")

if __name__ == "__main__":
    main()

