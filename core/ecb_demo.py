"""ECB vs CBC image comparison.

We take the raw pixel bytes of an image and encrypt them twice with the same
AES-256 key:

* ECB  - every 16-byte block is encrypted independently, so identical blocks
         give identical ciphertext. The picture's shape stays visible.
* CBC  - each block is XORed with the previous ciphertext block first (and a
         random IV starts the chain), so the result looks like pure noise.

Only the pixel bytes are encrypted (not the image file format), which lets us
turn the ciphertext straight back into a picture to *look* at the leak.
"""
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad
from PIL import Image, ImageDraw, ImageFont

MAX_SIDE = 400


def make_sample_image(width: int = 360, height: int = 270) -> Image.Image:
    """A simple logo-like picture with big flat colour areas (shows ECB leaks well)."""
    img = Image.new("RGB", (width, height), (18, 14, 44))
    d = ImageDraw.Draw(img)
    d.ellipse([50, 15, width - 50, height - 15], fill=(139, 92, 246))
    d.ellipse([85, 45, width - 85, height - 45], fill=(59, 130, 246))
    d.rectangle([width // 2 - 55, 115, width // 2 + 55, 205], fill=(250, 204, 21))
    d.ellipse([width // 2 - 32, 55, width // 2 + 32, 175], outline=(250, 204, 21), width=14)
    d.rectangle([width // 2 - 8, 148, width // 2 + 8, 182], fill=(18, 14, 44))
    try:
        font = ImageFont.load_default(size=22)
    except TypeError:        # very old Pillow
        font = ImageFont.load_default()
    d.text((width // 2 - 60, height - 38), "CRYPTLOCK", fill=(255, 255, 255), font=font)
    return img


def _to_image(data: bytes, size) -> Image.Image:
    return Image.frombytes("RGB", size, data)


def compare_modes(source: Image.Image):
    """Return (original, ecb_image, cbc_image), all the same size, RGB."""
    img = source.convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    raw = img.tobytes()
    padded = pad(raw, AES.block_size)

    key = get_random_bytes(32)                           # AES-256 key (demo only)
    ecb_bytes = AES.new(key, AES.MODE_ECB).encrypt(padded)
    cbc_bytes = AES.new(key, AES.MODE_CBC, iv=get_random_bytes(16)).encrypt(padded)

    # drop the padding so the byte count matches the pixel count again
    ecb_img = _to_image(ecb_bytes[:len(raw)], img.size)
    cbc_img = _to_image(cbc_bytes[:len(raw)], img.size)
    return img, ecb_img, cbc_img
