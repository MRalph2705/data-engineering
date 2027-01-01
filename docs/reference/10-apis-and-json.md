# APIs and JSON
lessons: 014
Many sources are APIs that return JSON. Always set a timeout and check the status code.
The setup starts a small practice API on your own computer.

```python setup
import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import requests, pandas as pd

ORDERS = [{"id": 1001, "customer": {"name": "Acme"}}, {"id": 1002, "customer": {}}, {"id": 1003}]

class Api(BaseHTTPRequestHandler):
    calls = 0
    def send(self, code, body, headers=()):
        data = json.dumps(body).encode()
        self.send_response(code)
        for key, value in headers:
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        Api.calls += 1
        q = parse_qs(urlparse(self.path).query)
        if self.path.startswith("/missing"):
            return self.send(404, {})
        if Api.calls == 2 and "page" in q:                 # one rate-limit answer
            return self.send(429, {}, [("Retry-After", "1")])
        page, size = int(q.get("page", [1])[0]), int(q.get("page_size", [500])[0])
        self.send(200, {"results": ORDERS[(page - 1) * size: page * size]})
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send(201, {"received": body})
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Api)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/orders"
```

### GET, check, read
Use: Get data. Stop with an error on a 4xx or 5xx answer.
```python
r = requests.get(url, params={"date": "2026-03-02"}, timeout=30)
r.raise_for_status()
print(r.status_code, len(r.json()["results"]))
try:
    requests.get(url.replace("orders", "missing"), timeout=30).raise_for_status()
except requests.HTTPError as error:
    print("HTTPError", error.response.status_code)
```

### Token and POST
Use: Send a token in a header. Send data as JSON.
```python
token = "practice-token"          # in real code, read it from an environment variable
r = requests.post(url, json={"orderId": 1001}, timeout=30,
                  headers={"Authorization": f"Bearer {token}"})
print(r.status_code, r.json())
```

### Nested values and flatten
Use: Read a key that can be missing.
```python
data = requests.get(url, timeout=30).json()["results"]
print([row.get("customer", {}).get("name") for row in data])
print(pd.json_normalize(data))
```

### Example: read all pages, with a limit on retries
Use: Session reuses the connection. Wait when the API says too many requests (429).
```python
def fetch_all(url, max_retries=5):
    rows, page, retries = [], 1, 0
    with requests.Session() as session:
        while True:
            r = session.get(url, params={"page": page, "page_size": 2}, timeout=30)
            if r.status_code == 429 and retries < max_retries:
                retries += 1
                time.sleep(int(r.headers.get("Retry-After", 5)))
                continue
            r.raise_for_status()
            batch = r.json()["results"]
            if not batch:
                return pd.json_normalize(rows)
            rows.extend(batch)
            page, retries = page + 1, 0

print(fetch_all(url)["id"].tolist())
```
