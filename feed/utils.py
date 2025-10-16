from io import BytesIO
from typing import Optional
from PIL import Image
from django.core.files.base import ContentFile


def compress_image_file(file, max_bytes: int, max_width: int = 1080) -> Optional[ContentFile]:
    try:
        img = Image.open(file)
        img = img.convert("RGB")
        # Resize if too wide
        if img.width > max_width:
            ratio = max_width / float(img.width)
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height))
        # Binary search on quality
        low, high = 50, 95
        best = None
        while low <= high:
            q = (low + high) // 2
            buf = BytesIO()
            img.save(buf, format="JPEG", quality=q, optimize=True)
            size = buf.tell()
            if size <= max_bytes:
                best = buf.getvalue()
                low = q + 1
            else:
                high = q - 1
        if best is None:
            # fallback to lowest quality attempted
            buf = BytesIO()
            img.save(buf, format="JPEG", quality=50, optimize=True)
            best = buf.getvalue()
        name = getattr(file, "name", "image.jpg")
        return ContentFile(best, name=name.rsplit(".", 1)[0] + ".jpg")
    except Exception:
        return None
