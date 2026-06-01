import time
import os
import psutil
from flask import Flask, jsonify, render_template, request
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# ── Prometheus Metrics ──────────────────────────────────────────────────────
REQUEST_COUNT = Counter(
    'flask_request_count_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)
REQUEST_LATENCY = Histogram(
    'flask_request_latency_seconds',
    'Request latency in seconds',
    ['endpoint']
)
ACTIVE_REQUESTS = Gauge('flask_active_requests', 'Active requests right now')
CPU_USAGE       = Gauge('flask_cpu_usage_percent', 'CPU usage percent')
MEMORY_USAGE    = Gauge('flask_memory_usage_percent', 'Memory usage percent')

APP_VERSION  = os.getenv("APP_VERSION",  "1.0.0")
APP_ENV      = os.getenv("APP_ENV",      "production")
BUILD_NUMBER = os.getenv("BUILD_NUMBER", "local")

@app.before_request
def before_request():
    request.start_time = time.time()
    ACTIVE_REQUESTS.inc()

@app.after_request
def after_request(response):
    latency = time.time() - request.start_time
    REQUEST_LATENCY.labels(endpoint=request.path).observe(latency)
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.path,
        status=response.status_code
    ).inc()
    ACTIVE_REQUESTS.dec()
    CPU_USAGE.set(psutil.cpu_percent(interval=None))
    MEMORY_USAGE.set(psutil.virtual_memory().percent)
    return response

@app.route('/')
def home():
    return render_template('index.html',
                           version=APP_VERSION,
                           env=APP_ENV,
                           build=BUILD_NUMBER)

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "version": APP_VERSION,
        "build": BUILD_NUMBER
    }), 200

@app.route('/api/info')
def info():
    return jsonify({
        "app": "Flask CI/CD Demo",
        "version": APP_VERSION,
        "build": BUILD_NUMBER,
        "environment": APP_ENV,
        "cpu_percent": psutil.cpu_percent(interval=None),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent
    })

@app.route('/metrics')
def metrics():
    CPU_USAGE.set(psutil.cpu_percent(interval=None))
    MEMORY_USAGE.set(psutil.virtual_memory().percent)
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
