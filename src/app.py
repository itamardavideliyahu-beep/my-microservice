from flask import Flask, jsonify
import os
import socket

app = Flask(__name__)

# Get version from environment variable (updated by CI/CD)
VERSION = os.getenv('APP_VERSION', '1.0.0')

@app.route('/')
def home():
    return jsonify({
        'message': 'Hello from my microservice!',
        'version': VERSION,
        'hostname': socket.gethostname()
    })

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200

@app.route('/version')
def version():
    return jsonify({'version': VERSION}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=False)
