
import cv2
import numpy as np


def apply_filter(image, filter_name):

    if filter_name == "Original":
        return image.copy()

    elif filter_name == "Grayscale":
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    elif filter_name == "Sepia":
        kernel = np.array([
            [0.272, 0.534, 0.131],
            [0.349, 0.686, 0.168],
            [0.393, 0.769, 0.189]
        ])

        return cv2.transform(image, kernel).clip(0, 255).astype(np.uint8)

    elif filter_name == "Vintage":
        sepia = apply_filter(image, "Sepia")
        rows, cols = image.shape[:2]

        x = np.linspace(-1, 1, cols)
        y = np.linspace(-1, 1, rows)

        xx, yy = np.meshgrid(x, y)
        mask = 1 - 0.35 * (xx ** 2 + yy ** 2)

        result = sepia.astype(np.float32)
        result *= mask[:, :, np.newaxis]

        return np.clip(result, 0, 255).astype(np.uint8)

    elif filter_name == "Red Tint":
        result = image.copy()
        result[:, :, 0] = result[:, :, 0] * 0.4
        result[:, :, 1] = result[:, :, 1] * 0.4
        return result

    elif filter_name == "Blue Tint":
        result = image.copy()
        result[:, :, 1] = result[:, :, 1] * 0.4
        result[:, :, 2] = result[:, :, 2] * 0.4
        return result

    elif filter_name == "Blur":
        return cv2.GaussianBlur(image, (25, 25), 0)

    elif filter_name == "Cartoon":
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 7)

        edges = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_MEAN_C,
            cv2.THRESH_BINARY,
            9,
            9
        )

        color = cv2.bilateralFilter(image, 9, 250, 250)

        return cv2.bitwise_and(
            color,
            color,
            mask=edges
        )

    return image
