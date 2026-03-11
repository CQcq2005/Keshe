from PIL import Image
import os

def save_pil_image(img: Image.Image, path: str, mkdir: bool = True):
    if mkdir:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)

def load_image(path: str):
    return Image.open(path).convert("RGB")
