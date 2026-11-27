from io import BytesIO
from pathlib import Path
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import InMemoryUploadedFile
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_UPLOAD = 12 * 1024 * 1024

def optimize_image(upload, field):
    """Decode raster uploads and re-encode, stripping metadata and active content."""
    if upload.size > MAX_UPLOAD:
        raise ValidationError('Images must be 12 MB or smaller.')
    try:
        upload.seek(0)
        with Image.open(upload) as original:
            if original.format not in ('JPEG', 'PNG', 'WEBP'):
                raise ValidationError('Upload a JPEG, PNG or WebP image.')
            if original.width * original.height > 25_000_000:
                raise ValidationError('Image exceeds 25 megapixels.')
            image = ImageOps.exif_transpose(original)
            image.load()
            image.thumbnail((1920, 1920), Image.Resampling.LANCZOS)
            alpha = 'A' in image.getbands() or 'transparency' in image.info
            image = image.convert('RGBA' if alpha else 'RGB')
            buf = BytesIO()
            if field in ('brand_logo','brand_symbol','brand_favicon','company_logo'):
                if field == 'brand_favicon': image.thumbnail((128,128))
                image.save(buf, format='PNG', optimize=True)
                ext, mime = '.png', 'image/png'
            else:
                image.save(buf, format='WEBP', quality=85, method=4)
                ext, mime = '.webp', 'image/webp'
    except (OSError, ValueError, Image.DecompressionBombError, UnidentifiedImageError) as exc:
        raise ValidationError('This file is not a readable image.') from exc
    finally:
        upload.seek(0)
    size = buf.tell(); buf.seek(0)
    return InMemoryUploadedFile(buf, field, Path(upload.name).stem + ext, mime, size, None)
