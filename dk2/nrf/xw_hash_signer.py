#!/usr/bin/env python3
"""Sign an nRF image hash with our keys (replaces hash_signer's dev keys).

usage: xw_hash_signer.py <digest-hex> <key-index>   (key file: $XW_NRF_KEYS)
Prints 0x<signature>.
"""
import json
import os
import sys

from trezorlib import _ed25519

digest, idx = bytes.fromhex(sys.argv[1]), int(sys.argv[2])
with open(os.environ["XW_NRF_KEYS"]) as f:
    keys = json.load(f)
priv = bytes.fromhex(keys["privkeys"][idx])
pub = _ed25519.publickey_unsafe(priv)
assert pub.hex() == keys["pubkeys"][idx], "key file inconsistent"
print("0x" + _ed25519.signature_unsafe(digest, priv, pub).hex())
