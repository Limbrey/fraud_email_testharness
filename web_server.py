from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from datetime import datetime
import os
from replay_engine import ReplayEngine
from filebeat_manager import FilebeatManager
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'email-replay-secret-key-change-in-production'
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize engines
CSV_PATH = '/home/limbrey/Downloads/emails.csv'
engine = ReplayEngine(CSV_PATH)
filebeat = FilebeatManager()

# Load emails on startup (limit to 10000 for testing)
print("Loading emails...")
engine.load_emails(max_count=10000)
print(f"Loaded {len(engine.emails)} emails")

# Background status broadcaster - update 5 times per second for smooth display
def broadcast_status():
    """Periodically broadcast status to connected clients."""
    while True:
        socketio.sleep(0.2)  # 5 times per second for smooth updates
        status = engine.get_status()
        # Add filebeat status occasionally (every 5th update = once per second)
        if int(datetime.now().timestamp() * 5) % 5 == 0:
            status['filebeat'] = filebeat.get_status()
            
        socketio.emit('status_update', status, namespace='/')

@app.route('/')
def index():
    """Serve the main UI."""
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_replay():
    """Start email replay."""
    data = request.json or {}
    
    time_accelerator = float(data.get('time_accelerator', 1.0))
    starting_date_str = data.get('starting_date')
    
    starting_date = None
    if starting_date_str:
        try:
            starting_date = datetime.fromisoformat(starting_date_str)
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    
    engine.start_replay(time_accelerator=time_accelerator, starting_date=starting_date)
    
    return jsonify({
        'status': 'started',
        'current_status': engine.get_status()
    })

@app.route('/api/stop', methods=['POST'])
def stop_replay():
    """Stop email replay."""
    engine.stop_replay()
    
    return jsonify({
        'status': 'stopped',
        'current_status': engine.get_status()
    })

@app.route('/api/set_speed', methods=['POST'])
def set_speed():
    """Update time accelerator."""
    data = request.json or {}
    time_accelerator = float(data.get('time_accelerator', 1.0))
    
    engine.set_time_accelerator(time_accelerator)
    
    return jsonify({
        'status': 'updated',
        'time_accelerator': engine.time_accelerator
    })

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current status."""
    status = engine.get_status()
    status['filebeat'] = filebeat.get_status()
    return jsonify(status)

# Filebeat API endpoints
@app.route('/api/filebeat/config', methods=['GET'])
def get_filebeat_config():
    """Get current Filebeat configuration."""
    return jsonify({'config': filebeat.get_config()})

@app.route('/api/filebeat/config', methods=['POST'])
def save_filebeat_config():
    """Save Filebeat configuration."""
    data = request.json or {}
    config = data.get('config')
    
    if not config:
        return jsonify({'error': 'No config provided'}), 400
        
    success = filebeat.save_config(config)
    if success:
        return jsonify({'status': 'saved'})
    else:
        return jsonify({'error': 'Failed to save config'}), 500

@app.route('/api/filebeat/control', methods=['POST'])
def control_filebeat():
    """Control Filebeat service."""
    data = request.json or {}
    action = data.get('action')
    
    if action not in ['start', 'stop', 'restart']:
        return jsonify({'error': 'Invalid action'}), 400
        
    success = filebeat.control_service(action)
    if success:
        return jsonify({'status': 'success', 'action': action})
    else:
        return jsonify({'error': 'Failed to execute action'}), 500

@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    print('Client connected')
    status = engine.get_status()
    status['filebeat'] = filebeat.get_status()
    emit('status_update', status)

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    print('Client disconnected')

if __name__ == '__main__':
    # Start status broadcaster in background
    socketio.start_background_task(broadcast_status)
    
    # Run HTTPS server
    cert_path = 'cert.pem'
    key_path = 'key.pem'
    
    if os.path.exists(cert_path) and os.path.exists(key_path):
        print("Starting HTTPS server on port 5000...")
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, 
                    ssl_context=(cert_path, key_path), allow_unsafe_werkzeug=True)
    else:
        print("WARNING: SSL certificates not found. Run generate_cert.sh first!")
        print("Starting HTTP server on port 5000...")
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
