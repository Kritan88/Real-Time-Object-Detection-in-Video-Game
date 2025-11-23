import os
import shutil
from sklearn.model_selection import train_test_split


def split_dataset_with_annotations(
        image_dir="shuffled_dataset",
        output_dir="custom_dataset",
        annotation_ext=".txt",
        train_ratio=0.7,
        val_ratio=0.2,
        test_ratio=0.1,
        random_state=42
):
    """
        Splits images and YOLO annotations into train/val/test sets while maintaining pairings.

        Args:
            image_dir (str): Directory containing shuffled images and annotations
            output_dir (str): Root output directory
            annotation_ext (str): YOLO annotation file extension (default: .txt)
            train_ratio (float): Proportion for training set (0.0-1.0)
            val_ratio (float): Proportion for validation set (0.0-1.0)
            test_ratio (float): Proportion for test set (0.0-1.0)
            random_state (int): Random seed for reproducibility

        Returns:
            dict: Counts of pairs in each set {'train': int, 'val': int, 'test': int}
        """
    # Validate ratios
    assert abs((train_ratio + val_ratio + test_ratio) - 1.0) < 0.001, "Ratios must sum to 1.0"

    # Create directory structure
    splits = ['train', 'val', 'test']
    for split in splits:
        os.makedirs(os.path.join(output_dir, split, "images"), exist_ok=True)
        os.makedirs(os.path.join(output_dir, split, "labels"), exist_ok=True)

    # Get base filenames (without extensions)
    image_files = [f for f in os.listdir(image_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    base_names = [os.path.splitext(f)[0] for f in image_files]

    # Verify annotation pairs
    valid_pairs = []
    for base in base_names:
        ann_file = f"{base}{annotation_ext}"
        if os.path.exists(os.path.join(image_dir, ann_file)):
            valid_pairs.append(base)
        else:
            print(f"Missing annotation: {ann_file}")

    # Split into train -> temp -> val/test
    train_bases, temp_bases = train_test_split(
        valid_pairs,
        test_size=(1.0 - train_ratio),
        random_state=random_state
    )

    # Split temp into val/test
    val_bases, test_bases = train_test_split(
        temp_bases,
        test_size=test_ratio / (test_ratio + val_ratio),
        random_state=random_state
    )

    # Copy paired files
    def copy_pairs(bases, split_name):
        for base in bases:
            # Find source image (handles multiple extensions)
            img_src = None
            for ext in ['.jpg', '.jpeg', '.png']:
                if os.path.exists(os.path.join(image_dir, f"{base}{ext}")):
                    img_src = f"{base}{ext}"
                    break

            if img_src:
                # Copy image
                shutil.copy2(
                    os.path.join(image_dir, img_src),
                    os.path.join(output_dir, split_name, "images", img_src)
                )
                # Copy annotation
                shutil.copy2(
                    os.path.join(image_dir, f"{base}{annotation_ext}"),
                    os.path.join(output_dir, split_name, "labels", f"{base}{annotation_ext}")
                )

    # Copy to respective directories
    copy_pairs(train_bases, 'train')
    copy_pairs(val_bases, 'val')
    copy_pairs(test_bases, 'test')

    # Print summary
    print(f"\nDataset split complete")
    print(f"Total valid pairs: {len(valid_pairs)}")
    print(f"Training set: {len(train_bases)} pairs ({train_ratio * 100:.0f}%)")
    print(f"Validation set: {len(val_bases)} pairs ({val_ratio * 100:.0f}%)")
    print(f"Test set: {len(test_bases)} pairs ({test_ratio * 100:.0f}%)")
    print(f"\nOutput structure:")
    print(f"  {output_dir}/")
    print(f"  ├── train/images/")
    print(f"  ├── train/labels/")
    print(f"  ├── val/images/")
    print(f"  ├── val/labels/")
    print(f"  ├── test/images/")
    print(f"  └── test/labels/")

    return {
        'train': len(train_bases),
        'val': len(val_bases),
        'test': len(test_bases)
    }


if __name__ == "__main__":
    # Example usage with custom ratios
    split_dataset_with_annotations(
        image_dir="shuffled_dataset",
        output_dir="custom_dataset",
        train_ratio=0.7,
        val_ratio=0.15,
        test_ratio=0.15,
        random_state=42
    )