#!/usr/bin/bash
CMD="$1"
NONCE=$(date +%s)
MSG="LYSANDER_CMD:${CMD}:${NONCE}"
TMP="/tmp/sig_$NONCE"
printf "%s" "$MSG" > "$TMP"
SIG=$(openssl pkeyutl -sign -inkey /root/.hfid/keys/global_root_ed25519 -rawin -in "$TMP" | base64 -w0)
rm -f "$TMP"

# Change this to your node IPs
for NODE in 127.0.0.1; do
  echo "=== $NODE ==="
  curl -s -X POST http://$NODE:8080/agent/exec \
    -H "X-HFID-Signature: $SIG" \
    -H "Content-Type: application/json" \
    -d "{\"cmd\":\"$CMD\",\"issuer\":\"JHammerZ-001\",\"nonce\":\"$NONCE\"}" | jq
done
