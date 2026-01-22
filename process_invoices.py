
import pymupdf
from PIL import Image
from pathlib import Path
import io
import base64


def normalize_invoice_image(img:Image.Image, 
                            max_width=1800
                            ) -> Image.Image:
    if img.width > max_width:
        ratio = max_width / img.width
        new_size = (max_width, int(img.height * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)

    return img


def load_invoice_images(file, filename: str) -> list[Image.Image]:
    """Takes uploaded file object + filename and returns images"""

    ext = Path(filename).suffix.lower()

    if ext == ".pdf":
        doc = pymupdf.open(stream=file.read(), filetype="pdf")
        images = []

        for page in doc:
            pix = page.get_pixmap()
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            images.append(img)

        return images

    elif ext in [".png", ".jpg", ".jpeg", ".webp"]:
        return [Image.open(file)]

    else:
        raise ValueError(f"Unsupported invoice type: {ext}")



def encode_image_from_path(image_path:str) -> str:
    """ Encodes an image to Base64

    Args:
        image_path (str): path to image on disk

    Returns:
        str: Base64 encoded image
    """
    with open(file=image_path, mode= "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")



if __name__ == "__main__":
    pass