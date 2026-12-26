import json
import threading
import time

import requests
from flask import Flask

app = Flask(__name__)

with open("sites.json") as f:
    SITES = json.load(f)

results = {}

def check(url):
    start = time.perf_counter()
    try:
        r = requests.get(url, timeout=5)
    except requests.RequestException:
        return "Caído"
    ms = round((time.perf_counter() - start) * 1000)
    status = "Arriba" if r.status_code < 400 else f"Error {r.status_code}"
    return f"{status} ({ms} ms)"

def monitor():
    while True:
        for url in SITES:
            now = time.strftime("%H:%M:%S")
            results[url] = f"{check(url)} a las {now}"
        time.sleep(60)

threading.Thread(target=monitor, daemon=True).start()

@app.route("/health")
def health():
    return {"status": "ok"}

@app.route("/")
def index():
    return "<br>".join(
        f"{url}: {results.get(url, 'Revisando...')}" for url in SITES
    )