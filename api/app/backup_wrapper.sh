#!/bin/bash
# Backup wrapper script that ensures proper environment for Django commands

# Load environment variables that would be available to the main process
export $(grep -v '^#' /proc/1/environ | tr '\0' '\n' | xargs)

cd /app

case "$1" in
    "dbbackup")
        /usr/local/bin/python manage.py dbbackup
        ;;
    "mediabackup")
        /usr/local/bin/python manage.py mediabackup
        ;;
    *)
        echo "Usage: $0 {dbbackup|mediabackup}"
        exit 1
        ;;
esac
