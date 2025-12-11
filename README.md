# Email Replay Test Harness

A web-based system for replaying email data from the Enron dataset with configurable time acceleration and date offset.

## Features

- 📧 **Email Replay**: Parses and replays emails from CSV dataset
- ⏱️ **Time Acceleration**: Replay at 0.1x to 1000x speed
- 📅 **Date Offset**: Set replay start date to avoid future timestamps
- 🌐 **Web UI**: Real-time control interface with WebSocket updates
- 🔒 **HTTPS**: Secure SSL/TLS support
- 📝 **Logging**: All replayed emails written to timestamped log files

## Installation

### 1. Generate SSL Certificate

```bash
bash generate_cert.sh
```

### 2. Install Dependencies

```bash
pip3 install -r requirements.txt
```

### 3. Verify CSV File

Ensure the email CSV file is at `/home/limbrey/Downloads/emails.csv`

## Usage

### Start the Server

```bash
python3 web_server.py
```

The server will start on `https://0.0.0.0:5000`

### Access the UI

1. Open browser to `https://<VM_EXTERNAL_IP>:5000`
2. Accept self-signed certificate warning
3. Use the control panel to manage replay

### Controls

- **Start/Stop**: Begin or pause email replay
- **Time Accelerator**: Adjust replay speed (0.1x - 1000x)
- **Starting Date**: Set the replay start date

### API Endpoints

- `POST /api/start` - Start replay
  ```json
  {
    "time_accelerator": 10.0,
    "starting_date": "2020-01-01T00:00:00"
  }
  ```

- `POST /api/stop` - Stop replay

- `POST /api/set_speed` - Update speed during replay
  ```json
  {
    "time_accelerator": 100.0
  }
  ```

- `GET /api/status` - Get current status

## Architecture

- **email_parser.py**: CSV parsing and email extraction
- **replay_engine.py**: Core replay logic with time acceleration
- **log_writer.py**: Log file management
- **web_server.py**: Flask HTTPS server with WebSocket support
- **static/**: Frontend UI files

## Log Files

Logs are written to the `logs/` directory with format:
```
email_replay_YYYYMMDD_HHMMSS.log
```

Each log entry includes:
- Adjusted timestamp
- From/To addresses
- Subject
- Original timestamp
- Email body

## Notes

- System loads 10,000 emails on startup (configurable in web_server.py)
- Self-signed certificate will show browser warning - safe to proceed
- For production, use Let's Encrypt certificate
