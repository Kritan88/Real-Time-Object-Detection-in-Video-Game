import os
import random
import shutil


def shuffle_dataset(dataset_path="raw_dataset", output_path="shuffled_dataset"):
    """
    Shuffles all images in the dataset and copies them to a new directory with randomized order.

    Args:
        dataset_path (str): Path to directory containing raw captured images
        output_path (str): Path where shuffled images will be saved

    Returns:
        list: Shuffled list of filenames that were copied
    """
    # Create output directory
    os.makedirs(output_path, exist_ok=True)

    # Get all image files and shuffle them
    image_files = [f for f in os.listdir(dataset_path) if f.endswith(('.jpg', '.jpeg', '.png'))]
    random.shuffle(image_files)

    # Copy files to new directory
    for filename in image_files:
        shutil.copy2(
            os.path.join(dataset_path, filename),
            os.path.join(output_path, filename)
        )

    print(f"Successfully shuffled {len(image_files)} images")
    print(f"Input: {dataset_path}")
    print(f"Output: {output_path}")
    return image_files


if __name__ == "__main__":
    # Direct function call with default parameters
    shuffle_dataset()