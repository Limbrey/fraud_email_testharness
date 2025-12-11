#!/bin/bash

echo "Installing Filebeat..."

# Download and install Filebeat (Debian)
curl -L -O https://artifacts.elastic.co/downloads/beats/filebeat/filebeat-8.11.1-amd64.deb
sudo dpkg -i filebeat-8.11.1-amd64.deb

# Create initial configuration
cat > filebeat.yml << 'EOFCONFIG'
filebeat.inputs:
- type: log
  enabled: true
  paths:
    - /home/limbrey/email-replay-harness/logs/*.log

output.console:
  pretty: true

# output.elasticsearch:
#   hosts: ["localhost:9200"]
EOFCONFIG

# Move config to correct location
sudo mv filebeat.yml /etc/filebeat/filebeat.yml
sudo chown root:root /etc/filebeat/filebeat.yml
sudo chmod 644 /etc/filebeat/filebeat.yml

# Allow the user to control filebeat service without password
echo "limbrey ALL=(root) NOPASSWD: /usr/bin/systemctl start filebeat, /usr/bin/systemctl stop filebeat, /usr/bin/systemctl restart filebeat, /usr/bin/systemctl status filebeat" | sudo tee /etc/sudoers.d/filebeat-control

# Allow user to edit config file (for the web UI)
sudo chown root:limbrey /etc/filebeat/filebeat.yml
sudo chmod 664 /etc/filebeat/filebeat.yml

echo "Filebeat installed and configured!"
