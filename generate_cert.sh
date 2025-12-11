#!/bin/bash

# Generate self-signed SSL certificate for HTTPS

echo "Generating self-signed SSL certificate..."

# Get the external IP of the VM
EXTERNAL_IP=$(curl -s -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/network-interfaces/0/access-configs/0/external-ip)

if [ -z "$EXTERNAL_IP" ]; then
    echo "Warning: Could not determine external IP. Using localhost."
    EXTERNAL_IP="localhost"
fi

echo "External IP: $EXTERNAL_IP"

# Generate private key and certificate
openssl req -x509 -newkey rsa:4096 -nodes \
    -keyout key.pem \
    -out cert.pem \
    -days 365 \
    -subj "/C=US/ST=State/L=City/O=EmailReplay/CN=$EXTERNAL_IP"

if [ $? -eq 0 ]; then
    echo "✓ Certificate generated successfully!"
    echo "  - Private key: key.pem"
    echo "  - Certificate: cert.pem"
    echo ""
    echo "Note: This is a self-signed certificate."
    echo "Your browser will show a security warning - click 'Advanced' and 'Proceed' to access."
else
    echo "✗ Certificate generation failed!"
    exit 1
fi
