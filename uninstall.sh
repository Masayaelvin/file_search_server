#!/bin/bash
SERVICE_NAME="file_search_server"
SERVICE_FILE="/etc/init.d/$SERVICE_NAME"

echo "🛑 Stopping and disabling the service..."
sudo service $SERVICE_NAME stop
sudo update-rc.d -f $SERVICE_NAME remove
sudo rm -f $SERVICE_FILE

echo "🔄 Reloading system..."
sudo systemctl daemon-reload || sudo initctl reload-configuration

# Ask user if they want to remove logs
read -p "Do you want to delete the server logs? (y/N): " DELETE_LOGS
if [[ "$DELETE_LOGS" == "y" || "$DELETE_LOGS" == "Y" ]]; then
    echo "🗑️ Deleting logs..."
    rm -rf "$(pwd)/logs"
fi

# Ask user if they want to uninstall dependencies
read -p "Do you want to remove installed Python dependencies? (y/N): " REMOVE_DEPS
if [[ "$REMOVE_DEPS" == "y" || "$REMOVE_DEPS" == "Y" ]]; then
    echo "📦 Uninstalling dependencies..."
    pip uninstall -r requirements.txt -y
fi

echo "✅ Uninstallation complete. The service has been removed."
