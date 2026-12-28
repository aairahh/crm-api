"""CRM API demo: a small web API that lists, opens and updates leads.

The rules match workflow.json. The leads are made up and kept in memory, so
they reset when the server stops. The server listens on this computer only.
"""
import hashlib
import hmac
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# Only a hash of the key is stored. The demo key is "demo-key": change it before real use.
KEY_HASH = "c48a01f49fd0f2cc404bc3cbbc80e91457a3d41bb429a695243de4c61794155c"
ALLOWED_STATUSES = ["New", "Contacted", "Visit booked", "Closed"]


def sample_leads():
    return [
        {"phone": "910000000001", "name": "Asha Demo", "level": "HOT", "status": "New"},
        {"phone": "910000000002", "name": "Ravi Demo", "level": "WARM", "status": "Contacted"},
    ]


def key_is_right(key):
    """Compare hashes, so the real key never has to be stored."""
    key_hash = hashlib.sha256(str(key).encode()).hexdigest()
    return hmac.compare_digest(key_hash, KEY_HASH)


def handle(request, leads):
    """Return (HTTP code, answer) for one request."""
    if not key_is_right(request.get("key", "")):
        return 401, {"ok": False, "error": "wrong key"}

    action = request.get("action")
    if action == "list":
        return 200, {"ok": True, "count": len(leads), "leads": leads}
    if action not in ("get", "update"):
        return 400, {"ok": False, "error": "unknown action"}

    phone = str(request.get("phone", ""))
    lead = next((lead for lead in leads if lead["phone"] == phone), None)
    if lead is None:
        return 404, {"ok": False, "error": "lead not found"}
    if action == "update":
        if request.get("status") not in ALLOWED_STATUSES:
            return 400, {"ok": False, "error": "status not allowed"}
        lead["status"] = request["status"]
    return 200, {"ok": True, "lead": lead}


class Handler(BaseHTTPRequestHandler):
    leads = sample_leads()

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            request = json.loads(self.rfile.read(length))
            if not isinstance(request, dict):
                raise ValueError
        except ValueError:
            code, answer = 400, {"ok": False, "error": "send one JSON object"}
        else:
            code, answer = handle(request, self.leads)
        body = json.dumps(answer).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("CRM API demo on http://localhost:8000 (press Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
