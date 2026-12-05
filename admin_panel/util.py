# utils.py

from io import BytesIO

from PIL import Image
from django.core.files.base import ContentFile


MAX_IMAGE_SIZE = 120 * 1024
MAX_IMAGE_DIMENSION = 2400


def compress_image(image_file):

    if not image_file:
        return image_file

    image_file.seek(0)

    image = Image.open(image_file)

    image = image.convert('RGB')

    image.thumbnail(
        (MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION),
        Image.Resampling.LANCZOS
    )

    quality = 85

    output = BytesIO()

    while quality >= 30:

        output.seek(0)
        output.truncate(0)

        image.save(
            output,
            format='JPEG',
            quality=quality,
            optimize=True
        )

        if output.tell() <= MAX_IMAGE_SIZE:
            break

        quality -= 5

    # If still larger than the target, progressively reduce dimensions.
    while output.tell() > MAX_IMAGE_SIZE and image.width > 600:

        new_width = int(image.width * 0.85)
        new_height = int(image.height * 0.85)

        image = image.resize(
            (new_width, new_height),
            Image.Resampling.LANCZOS
        )

        output.seek(0)
        output.truncate(0)

        image.save(
            output,
            format='JPEG',
            quality=30,
            optimize=True
        )

    output.seek(0)

    original_name = image_file.name.rsplit('.', 1)[0]

    return ContentFile(
        output.read(),
        name=f'{original_name}.jpg'
    )