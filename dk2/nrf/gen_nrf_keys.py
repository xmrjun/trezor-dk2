#!/usr/bin/env python3
"""Generate our own nRF MCUboot signing keys (2-of-3 ed25519, like Trezor's).

Writes the private keys to the key file given as argument (refuses to
overwrite), prints only the public keys.
"""
import json
import os
import sys

from trezorlib import _ed25519

path = sys.argv[1]
if os.path.exists(path):
    sys.exit(f"{path} exists, refusing to overwrite")

priv = [os.urandom(32) for _ in range(3)]
pub = [_ed25519.publickey_unsafe(k) for k in priv]
data = {
    "comment": "xw1 nRF MCUboot signing keys (ed25519, any 2 of 3). Keep secret.",
    "privkeys": [k.hex() for k in priv],
    "pubkeys": [p.hex() for p in pub],
}
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, "w") as f:
    json.dump(data, f, indent=2)
for i, p in enumerate(pub):
    print(f"pubkey{i} {p.hex()}")
