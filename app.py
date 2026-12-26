import json
import threading
import time

import requests
from flask import Flask, render_template_string

app = Flask(__name__)

with open("sites.json") as f:
    SITES = json.load(f)

results = {}

def check(url):
    start = time.perf_counter()
    try:
        r = requests.get(url, timeout=5)
    except requests.RequestException:
        return "Down"
    ms = round((time.perf_counter() - start) * 1000)
    status = "Up" if r.status_code < 400 else f"Error {r.status_code}"
    return f"{status} ({ms} ms)"

def monitor():
    while True:
        for url in SITES:
            now = time.strftime("%H:%M:%S")
            results[url] = f"{check(url)} at {now}"
        time.sleep(60)

threading.Thread(target=monitor, daemon=True).start()

@app.route("/health")
def health():
    return {"status": "ok"}

PAGE = """
<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="60">
<title>Website Monitor</title>
<style>
  body { font-family: sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }
  td { padding: .5rem; border-bottom: 1px solid #ddd; }
  .up { color: green; } .down { color: red; }
</style>
<h1>Website Monitor</h1>
<table>
  {% for url in sites %}
  {% set result = results.get(url, "Checking...") %}
  <tr>
    <td>{{ url }}</td>
    <td class="{{ 'up' if result.startswith('Up') else '' if result == 'Checking...' else 'down' }}">{{ result }}</td>
  </tr>
  {% endfor %}
</table>
"""

@app.route("/")
def index():
    return render_template_string(PAGE, sites=SITES, results=results)