#!/usr/bin/env python2
# -*- coding: utf-8 -*-

"""
Simple ABE microservice (Python 2) exposing AC17 CP-ABE via HTTP.
Endpoints:
- POST /setup -> initializes keys (held in memory)
- POST /keygen { attributes: [...] } -> returns user private key
- POST /encrypt { message, policy } -> returns ciphertext
- POST /decrypt { ciphertext, key } -> returns plaintext (base64)

Note: This is a demo service. Keys are held in-memory for the container lifecycle.
"""

from __future__ import print_function
import json
import base64
import os
from flask import Flask, request, jsonify

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

# Make abe_library importable
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'abe_library'))

from charm.toolbox.pairinggroup import PairingGroup, GT
from ABE.ac17 import AC17CPABE

app = Flask(__name__)

# Global in-memory state (demo only)
STATE = {
    'group': None,
    'cpabe': None,
    'pk': None,
    'msk': None
}


# Python 2/3 compatibility helpers
try:
    unicode  # type: ignore[name-defined]
except NameError:
    unicode = str  # type: ignore[assignment]

STRING_TYPES = (str, unicode)


def ensure_initialized():
    if STATE['cpabe'] is None:
        group = PairingGroup('MNT224')
        cpabe = AC17CPABE(group, 2)
        pk, msk = cpabe.setup()
        STATE['group'] = group
        STATE['cpabe'] = cpabe
        STATE['pk'] = pk
        STATE['msk'] = msk


def _serialize_obj(obj):
    """Recursively serialize objects; group elements -> base64 with marker."""
    # Primitives
    if obj is None or isinstance(obj, (bool, int, float)):
        return obj
    if isinstance(obj, STRING_TYPES):
        return obj
    if isinstance(obj, bytes):
        return {'__bytes__': True, 'v': base64.b64encode(obj).decode('utf-8')}
    # Lists/tuples
    if isinstance(obj, (list, tuple)):
        return [_serialize_obj(x) for x in obj]
    # Dicts
    if isinstance(obj, dict):
        result = {}
        for k, v in obj.items():
            # Special handling for policy objects - store as str representation
            if k == 'policy':
                result[k] = str(v)
            else:
                result[k] = _serialize_obj(v)
        return result
    # Try group element serialization
    try:
        enc = base64.b64encode(STATE['group'].serialize(obj))
        return {'__grp__': True, 'v': enc}
    except Exception:
        # Fallback to string repr
        return repr(obj)


def _deserialize_obj(obj):
    """Recursively deserialize objects; restore group elements from marker."""
    if obj is None or isinstance(obj, (bool, int, float)):
        return obj
    if isinstance(obj, STRING_TYPES):
        return obj
    if isinstance(obj, dict) and obj.get('__bytes__') is True and 'v' in obj:
        try:
            return base64.b64decode(obj['v'])
        except Exception:
            return obj
    if isinstance(obj, list):
        return [_deserialize_obj(x) for x in obj]
    if isinstance(obj, dict):
        if obj.get('__grp__') is True and 'v' in obj:
            try:
                raw = base64.b64decode(obj['v'])
                return STATE['group'].deserialize(raw)
            except Exception:
                return obj
        # Special handling: policy is stored as string repr, recreate policy object
        result = {}
        for k, v in obj.items():
            if k == 'policy' and isinstance(v, STRING_TYPES):
                # Recreate policy from string representation
                from ABE.msp import MSP
                msp = MSP(STATE['group'], False)
                # Ensure v is a str, not unicode
                policy_str = str(v)
                result[k] = msp.createPolicy(policy_str)
            else:
                result[k] = _deserialize_obj(v)
        return result
    return obj


def _derive_aes_key(element):
    """Derive a symmetric key from a GT element using SHA-256."""
    serialized = STATE['group'].serialize(element)
    digest = hashes.Hash(hashes.SHA256(), backend=default_backend())
    digest.update(serialized)
    return digest.finalize()


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'}), 200


@app.route('/setup', methods=['POST'])
def setup():
    ensure_initialized()
    return jsonify({'status': 'ok'}), 200


@app.route('/keygen', methods=['POST'])
def keygen():
    ensure_initialized()
    data = request.get_json(force=True) or {}
    attrs = data.get('attributes') or []
    # Convert "Role:Doctor" to "ROLDOCTOR" (single word, uppercase)
    attr_list = [str(a).upper().replace(':', '').replace('_', '') for a in attrs]
    key = STATE['cpabe'].keygen(STATE['pk'], STATE['msk'], attr_list)
    return jsonify({'key': _serialize_obj(key)}), 200


@app.route('/encrypt', methods=['POST'])
def encrypt():
    ensure_initialized()
    data = request.get_json(force=True) or {}
    message = data.get('message', '')
    policy = data.get('policy', '')

    # Normalise message to UTF-8 bytes (handle unicode with non-ASCII characters)
    if isinstance(message, bytes):
        msg_bytes = message
    elif isinstance(message, unicode):  # type: ignore[name-defined]
        msg_bytes = message.encode('utf-8')
    else:
        msg_bytes = unicode(message).encode('utf-8')  # type: ignore[name-defined]

    # Normalise policy to unicode string for downstream formatting
    if isinstance(policy, bytes):
        policy_value = policy.decode('utf-8')
    elif isinstance(policy, unicode):  # type: ignore[name-defined]
        policy_value = policy
    else:
        policy_value = unicode(policy)  # type: ignore[name-defined]

    # Convert policy to CP-ABE friendly format e.g. Role:Doctor -> ROLDOCTOR
    policy_internal = policy_value.upper().replace(':', '').replace('_', '').replace(' AND ', ' and ').replace(' OR ', ' or ')
    if not policy_internal.startswith('('):
        policy_internal = '(' + policy_internal + ')'
    # Charm (Python 2) expects a native str for policy parsing
    if isinstance(policy_internal, unicode):  # type: ignore[name-defined]
        policy_internal_bytes = policy_internal.encode('utf-8')
    else:
        policy_internal_bytes = policy_internal

    # Encrypt a random GT session key with CP-ABE
    session_key_elem = STATE['group'].random(GT)
    abe_ciphertext = STATE['cpabe'].encrypt(STATE['pk'], session_key_elem, policy_internal_bytes)

    # Derive AES key and encrypt the message
    aes_key = _derive_aes_key(session_key_elem)
    aesgcm = AESGCM(aes_key)
    nonce = os.urandom(12)
    sym_ciphertext = aesgcm.encrypt(nonce, msg_bytes, None)

    payload = {
        'ct': _serialize_obj(abe_ciphertext),
        'nonce': base64.b64encode(nonce).decode('utf-8'),
        'data': base64.b64encode(sym_ciphertext).decode('utf-8'),
        'enc': 'aes-gcm',
        'version': 2,
        'policy': policy_value
    }

    return jsonify({'ciphertext': payload}), 200


@app.route('/decrypt', methods=['POST'])
def decrypt():
    ensure_initialized()
    data = request.get_json(force=True) or {}
    ciphertext_payload = data.get('ciphertext') or {}
    key = _deserialize_obj(data.get('key'))
    if not ciphertext_payload or not key:
        return jsonify({'error': 'ciphertext and key are required'}), 400
    # New-format hybrid ciphertext
    if 'ct' in ciphertext_payload and ('data' in ciphertext_payload or 'sym_ciphertext' in ciphertext_payload):
        abe_ct_serialized = ciphertext_payload.get('ct')
        nonce_b64 = ciphertext_payload.get('nonce')
        data_b64 = ciphertext_payload.get('data') or ciphertext_payload.get('sym_ciphertext')

        if not abe_ct_serialized or not nonce_b64 or not data_b64:
            return jsonify({'error': 'invalid ciphertext payload'}), 400

        abe_ct = _deserialize_obj(abe_ct_serialized)
        rec = STATE['cpabe'].decrypt(STATE['pk'], abe_ct, key)
        if rec is None:
            return jsonify({'authorized': False}), 200
        aes_key = _derive_aes_key(rec)
        try:
            nonce = base64.b64decode(nonce_b64)
            sym_ciphertext = base64.b64decode(data_b64)
        except Exception:
            return jsonify({'error': 'invalid encoding'}), 400

        aesgcm = AESGCM(aes_key)
        try:
            plaintext = aesgcm.decrypt(nonce, sym_ciphertext, None)
        except Exception:
            return jsonify({'authorized': False}), 200

        try:
            message = plaintext.decode('utf-8')
        except UnicodeDecodeError:
            message = plaintext.decode('utf-8', errors='replace')

        return jsonify({'authorized': True, 'message': message}), 200

    # Legacy ciphertext (pre-hybrid) fallback
    ciphertext_legacy = _deserialize_obj(ciphertext_payload)
    rec = STATE['cpabe'].decrypt(STATE['pk'], ciphertext_legacy, key)
    if rec is None:
        return jsonify({'authorized': False}), 200
    original = ciphertext_legacy.get('original_message')
    if original is None:
        return jsonify({'authorized': True, 'message': None}), 200
    try:
        msg_bytes = base64.b64decode(original)
    except Exception:
        msg_bytes = None
    if msg_bytes is None:
        return jsonify({'authorized': True, 'message': None}), 200
    try:
        message = msg_bytes.decode('utf-8')
    except UnicodeDecodeError:
        message = msg_bytes.decode('utf-8', errors='replace')
    return jsonify({'authorized': True, 'message': message}), 200


if __name__ == '__main__':
    # Default: listen on 0.0.0.0:8080
    app.run(host='0.0.0.0', port=8080)
