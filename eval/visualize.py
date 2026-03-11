from PIL import Image
import matplotlib.pyplot as plt


def compare_images(image_before, image_after, save_path=None, title="RIVE Comparison"):
    """
    将原图和编辑图拼接并展示。
    """

    before = Image.open(image_before)
    after = Image.open(image_after)

    plt.figure(figsize=(10, 5))

    plt.subplot(1, 2, 1)
    plt.imshow(before)
    plt.title("Before Editing")
    plt.axis("off")

    plt.subplot(1, 2, 2)
    plt.imshow(after)
    plt.title("After Editing")
    plt.axis("off")

    if save_path:
        plt.savefig(save_path, dpi=150)

    plt.show()
