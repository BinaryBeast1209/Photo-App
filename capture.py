
import cv2
import os
from datetime import datetime


def save_photo(image, folder="photos"):

    os.makedirs(folder, exist_ok=True)

    filename = datetime.now().strftime(
        "photo_%Y%m%d_%H%M%S_%f.jpg"
    )

    filepath = os.path.join(folder, filename)

    success = cv2.imwrite(filepath, image)

    if success:
        return filepath

    return None
