"""RepairBounty escrow on Stellar TESTNET only.

Flow: learner locks XLM into an escrow account with a memo naming the
misconception bounty. If the transfer question is answered correctly the
escrow releases to the tutor; if wrong, it refunds the learner.
Every step is a real testnet transaction with a verifiable hash.
"""
import json, os, urllib.request
from stellar_sdk import Keypair, Network, Server, TransactionBuilder, Asset

HORIZON = "https://horizon-testnet.stellar.org"
FRIENDBOT = "https://friendbot.stellar.org"
KEYS_FILE = os.path.join(os.path.dirname(__file__), "testnet_keys.json")  # testnet only, gitignored

def load_or_create_accounts():
    if os.path.exists(KEYS_FILE):
        return json.load(open(KEYS_FILE))
    accounts = {}
    for role in ("learner", "escrow", "tutor"):
        kp = Keypair.random()
        req = urllib.request.Request(f"{FRIENDBOT}/?addr={kp.public_key}",
                                     headers={"User-Agent": "RepairBounty/0.1 (testnet hackathon demo)"})
        urllib.request.urlopen(req, timeout=30).read()
        accounts[role] = {"public": kp.public_key, "secret": kp.secret}
    json.dump(accounts, open(KEYS_FILE, "w"), indent=2)
    return accounts

def _pay(server, src_secret, dest_public, amount_xlm, memo):
    src = Keypair.from_secret(src_secret)
    acct = server.load_account(src.public_key)
    tx = (TransactionBuilder(acct, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
          .add_text_memo(memo[:28])
          .append_payment_op(dest_public, Asset.native(), str(amount_xlm))
          .set_timeout(30).build())
    tx.sign(src)
    resp = server.submit_transaction(tx)
    return resp["hash"]

def lock(server, a, amount, misconception_id):
    return _pay(server, a["learner"]["secret"], a["escrow"]["public"], amount,
                f"RB-LOCK:{misconception_id}")

def release(server, a, amount, misconception_id):
    return _pay(server, a["escrow"]["secret"], a["tutor"]["public"], amount,
                f"RB-RELEASE:{misconception_id}")

def refund(server, a, amount, misconception_id):
    return _pay(server, a["escrow"]["secret"], a["learner"]["public"], amount,
                f"RB-REFUND:{misconception_id}")

def balances(server, a):
    out = {}
    for role, k in a.items():
        acct = server.accounts().account_id(k["public"]).call()
        out[role] = next(b["balance"] for b in acct["balances"] if b["asset_type"] == "native")
    return out

if __name__ == "__main__":
    server = Server(HORIZON)
    a = load_or_create_accounts()
    print("accounts:", {r: k["public"] for r, k in a.items()})
    print("balances before:", balances(server, a))
    demo = {}
    demo["lock_correct_path"] = lock(server, a, "5", "heavy-falls-faster")
    demo["release"] = release(server, a, "5", "heavy-falls-faster")
    demo["lock_wrong_path"] = lock(server, a, "5", "add-num-and-denom")
    demo["refund"] = refund(server, a, "5", "add-num-and-denom")
    print("balances after:", balances(server, a))
    json.dump({"accounts": {r: k["public"] for r, k in a.items()}, "tx": demo},
              open(os.path.join(os.path.dirname(__file__), "demo_txs.json"), "w"), indent=2)
    for name, h in demo.items():
        print(name, h, f"https://stellar.expert/explorer/testnet/tx/{h}")
