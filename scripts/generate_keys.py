"""RSA 密钥对生成脚本"""
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import os

KEY_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "keys")


def generate_key_pair(name: str):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    os.makedirs(KEY_DIR, exist_ok=True)
    with open(os.path.join(KEY_DIR, f"{name}_private.pem"), "wb") as f:
        f.write(private_pem)
    with open(os.path.join(KEY_DIR, f"{name}_public.pem"), "wb") as f:
        f.write(public_pem)

    print(f"Generated {name} key pair in {KEY_DIR}/")


if __name__ == "__main__":
    generate_key_pair("merchant")
    generate_key_pair("platform")
    print("Done. Keys generated for merchant and platform.")
