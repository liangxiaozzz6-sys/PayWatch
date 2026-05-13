"""飞书事件解密 + 签名验证"""
import base64
import hashlib
import json


def decrypt_event(encrypted: str, encrypt_key: str) -> dict:
    """解密飞书事件 payload（AES-256-CBC）"""
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    key = hashlib.sha256(encrypt_key.encode()).digest()
    data = base64.b64decode(encrypted)
    iv = data[:16]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    decrypted = decryptor.update(data[16:]) + decryptor.finalize()
    pad_len = decrypted[-1]
    decrypted = decrypted[:-pad_len]
    return json.loads(decrypted.decode("utf-8"))


def verify_signature(timestamp: str, nonce: str, encrypt_key: str, body: str, signature: str) -> bool:
    """验证飞书 webhook 签名"""
    content = timestamp + nonce + encrypt_key + body
    computed = hashlib.sha256(content.encode()).hexdigest()
    return computed == signature
