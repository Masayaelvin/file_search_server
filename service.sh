#!/bin/bash
SERVICE_NAME="file_search_server"

case "$1" in
    start)
        echo "🔹 Starting $SERVICE_NAME service..."
        sudo service $SERVICE_NAME start
        ;;
    stop)
        echo "🔹 Stopping $SERVICE_NAME service..."
        sudo service $SERVICE_NAME stop
        ;;
    restart)
        echo "🔹 Restarting $SERVICE_NAME service..."
        sudo service $SERVICE_NAME restart
        ;;
    status)
        echo "🔹 Checking status of $SERVICE_NAME service..."
        sudo service $SERVICE_NAME status
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status}"
        exit 1
        ;;
esac
