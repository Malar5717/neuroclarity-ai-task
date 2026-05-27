import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from scipy.ndimage import label

MIN_BLOB_SIZE = 15

def load(path: str) -> np.ndarray:
    image = Image.open(path)
    grayscale_image = image.convert("L")
    return np.array(grayscale_image, dtype=np.float64)


def mirror(image: np.ndarray) -> np.ndarray:
    return np.fliplr(image)


def compute_asymmetry_map(original_image: np.ndarray) -> np.ndarray:
    mirrored_image = mirror(original_image)

    numerator = original_image - mirrored_image
    denominator = (original_image + mirrored_image) / 2.0

    # remains as 0, no error (for division by zero)
    asymmetry_map = np.zeros_like(denominator)

    valid = denominator > 0
    asymmetry_map[valid] = (
        numerator[valid] / denominator[valid]
    )
    return asymmetry_map


def get_threshold(ai: np.ndarray) -> float:
    median = np.median(ai)
    vary = np.abs(ai - median)
    deviation = np.median(vary)

    # sensitive threshold
    threshold = median + (1 * deviation)
    return threshold


def get_mask(ai: np.ndarray, threshold: float) -> np.ndarray:
    return ai >= threshold


def visualize_detection(image: np.ndarray, ai_map: np.ndarray, mask: np.ndarray, output_path: str = "output.png"):

    labeled, n = label(mask, np.ones((3, 3)))

    best_blob = None
    best_strength = -1

    for i in range(1, n + 1):
        coords = np.argwhere(labeled == i)

        # tiny blob? noise, ignore
        if len(coords) < MIN_BLOB_SIZE:
            continue

        strength = np.sum(
            ai_map[
                coords[:, 0],
                coords[:, 1]
            ]
        )

        if strength > best_strength:
            best_strength = strength
            best_blob = coords

    if best_blob is None:
        print("No anomaly detected.")
        return

    rows = best_blob[:, 0]
    cols = best_blob[:, 1]

    pad = 12

    x_min = max(0, int(cols.min()) - pad)
    x_max = min(image.shape[1] - 1, int(cols.max()) + pad)

    y_min = max(0, int(rows.min()) - pad)
    y_max = min(image.shape[0] - 1, int(rows.max()) + pad)

    width = image.shape[1]

    # mirrored expected region
    mirror_x_min = width - 1 - x_max
    mirror_x_max = width - 1 - x_min

    fig, ax = plt.subplots(figsize=(8, 8))

    ax.imshow(image, cmap="gray")

    # solid green = anomaly
    anomaly_box = plt.Rectangle(
        (x_min, y_min),
        x_max - x_min + 1,
        y_max - y_min + 1,
        edgecolor="lime",
        linewidth=2,
        fill=False
    )

    # dashed red = expected symmetric region
    expected_box = plt.Rectangle(
        (mirror_x_min, y_min),
        mirror_x_max - mirror_x_min + 1,
        y_max - y_min + 1,
        edgecolor="red",
        linewidth=2,
        linestyle="--",
        fill=False
    )

    ax.add_patch(anomaly_box)
    ax.add_patch(expected_box)

    cx = (x_min + x_max) // 2
    cy = (y_min + y_max) // 2

    plt.axis("off")

    plt.savefig(output_path, bbox_inches="tight", pad_inches=0)
    plt.show()

    print(f"Saved result")


def main(image_path: str):
    image = load(image_path)
    ai_map = compute_asymmetry_map(image)
    positive_values = ai_map[ai_map > 0]

    threshold = get_threshold(positive_values)
    mask = get_mask(ai_map, threshold)

    visualize_detection(image, ai_map, mask)
    return 0


if __name__ == "__main__":
    main("input.jpeg")