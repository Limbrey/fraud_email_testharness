# Fix for line 105 in web_server.py
import sys
with open('web_server.py', 'r') as f:
    content = f.read()

content = content.replace(
    "socketio.run(app, host='0.0.0.0', port=5000, debug=False, \n                    ssl_context=(cert_path, key_path))",
    "socketio.run(app, host='0.0.0.0', port=5000, debug=False, \n                    ssl_context=(cert_path, key_path), allow_unsafe_werkzeug=True)"
)

content = content.replace(
    "socketio.run(app, host='0.0.0.0', port=5000, debug=False)",
    "socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)"
)

with open('web_server.py', 'w') as f:
    f.write(content)

print("Fixed web_server.py")
