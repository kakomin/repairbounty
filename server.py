"""RepairBounty demo server. Run: python server.py  -> http://localhost:8321
Testnet only. Keys are generated locally by friendbot on first run and
stored in testnet_keys.json (gitignored, worthless testnet funds)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from stellar_sdk import Server
import escrow

stellar = Server(escrow.HORIZON)
accounts = escrow.load_or_create_accounts()
BOUNTY_XLM = "5"

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = open("index.html", "rb").read()
            self.send_response(200); self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            self._json({"accounts": {r: k["public"] for r, k in accounts.items()},
                        "balances": escrow.balances(stellar, accounts),
                        "bounty_xlm": BOUNTY_XLM, "network": "testnet"})
        else:
            self._json({"error": "not found"}, 404)
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        mid = str(data.get("misconception_id", "demo"))[:20]
        try:
            if self.path == "/api/lock":
                h = escrow.lock(stellar, accounts, BOUNTY_XLM, mid)
            elif self.path == "/api/settle":
                h = (escrow.release(stellar, accounts, BOUNTY_XLM, mid) if data.get("correct")
                     else escrow.refund(stellar, accounts, BOUNTY_XLM, mid))
            else:
                return self._json({"error": "not found"}, 404)
        except Exception as e:
            return self._json({"error": str(e)}, 500)
        self._json({"tx": h, "explorer": f"https://stellar.expert/explorer/testnet/tx/{h}",
                    "balances": escrow.balances(stellar, accounts)})

if __name__ == "__main__":
    print("RepairBounty (Stellar testnet) at http://localhost:8321")
    HTTPServer(("127.0.0.1", 8321), H).serve_forever()
