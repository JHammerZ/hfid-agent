#!/usr/bin/python3
import time, subprocess, base64
from flask import Flask, request, abort, jsonify
from cryptography.hazmat.primitives import serialization

app = Flask(__name__)

# Load pubkey directly from file - no heredoc issues
with open("/root/.hfid/keys/global_root_ed25519", "rb") as key_file:
    private_key = serialization.load_pem_private_key(key_file.read(), password=None)
    pubkey = private_key.public_key()

used_nonces = set()

@app.route('/agent/exec', methods=['POST'])
def exec_cmd():
    sig = request.headers.get('X-HFID-Signature')
    d = request.get_json()
    cmd, issuer, nonce = d.get('cmd'), d.get('issuer'), str(d.get('nonce',''))
    
    if issuer != "JHammerZ-001": abort(403, "Issuer not global_root")
    if abs(time.time() - int(nonce)) > 60: abort(403, "Nonce expired")
    if nonce in used_nonces: abort(403, "Nonce reused")
    used_nonces.add(nonce)
    
    msg = f"LYSANDER_CMD:{cmd}:{nonce}".encode()
    try: pubkey.verify(base64.b64decode(sig), msg)
    except: abort(403, "Invalid signature")
    
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return jsonify({"stdout": r.stdout, "stderr": r.stderr, "code": r.returncode})

if __name__ == '__main__': app.run(host='0.0.0.0', port=8080)
