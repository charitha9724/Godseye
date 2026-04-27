# prepare_dataset.py
import os
from crypto_utils import encrypt_bytes

PLAIN_DIR = "assets_plain"
ENC_DIR = "assets_encrypted"


def ensure_dirs():
    if not os.path.exists(PLAIN_DIR):
        raise FileNotFoundError(
            f"Put your clear face images in '{PLAIN_DIR}' first."
        )
    if not os.path.exists(ENC_DIR):
        os.makedirs(ENC_DIR)


def encrypt_dataset():
    ensure_dirs()

    for file in os.listdir(PLAIN_DIR):
        if not file.lower().endswith((".jpg", ".jpeg", ".png")):
            continue

        name, _ = os.path.splitext(file)
        src_path = os.path.join(PLAIN_DIR, file)
        dst_path = os.path.join(ENC_DIR, f"{name}.enc")

        with open(src_path, "rb") as f:
            img_bytes = f.read()

        enc_bytes = encrypt_bytes(img_bytes)

        with open(dst_path, "wb") as f:
            f.write(enc_bytes)

        print(f"[INFO] Encrypted {file} -> {dst_path}")

    print("\nDone. You can now use 'assets_encrypted/' with the app.")
    print("Optional: delete 'assets_plain/' to remove clear images.")


if __name__ == "__main__":
    encrypt_dataset()
