#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip nginx mysql-client rsync

sudo mkdir -p /opt/infrapulse /etc/infrapulse
sudo chown -R ubuntu:ubuntu /opt/infrapulse

echo "Bootstrap complete. Place production .env in /etc/infrapulse/.env before starting service."
