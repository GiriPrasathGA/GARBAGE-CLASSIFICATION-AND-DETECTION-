import os
import shutil
from random import shuffle

# --- CONFIGURATION ---
DATA_ROOT = 'data'
RAW_DIR = os.path.join(DATA_ROOT, 'raw')
PROCESSED_DIR = os.path.join(DATA_ROOT, 'processed')

# Define split percentages
SPLIT_RATIOS = {
    'train': 0.80,
    'valid': 0.10,
    'test': 0.10
}

def create_dirs():
    """Ensures the target directories for processed data exist."""
    print("Ensuring processed data directories exist...")
    for split in SPLIT_RATIOS.keys():
        os.makedirs(os.path.join(PROCESSED_DIR, split, 'images'), exist_ok=True)
        os.makedirs(os.path.join(PROCESSED_DIR, split, 'labels'), exist_ok=True)
    print("Directories confirmed.")

def split_data():
    """Reads all images and splits them according to defined ratios."""
    image_dir = os.path.join(RAW_DIR, 'images')
    label_dir = os.path.join(RAW_DIR, 'labels')
    
    if not os.path.isdir(image_dir) or not os.listdir(image_dir):
        print(f"ERROR: Raw images directory not found or empty: {image_dir}")
        print("Please place all images in data/raw/images/ and labels in data/raw_full/labels/")
        return

    # Get a list of all image base filenames (without extension)
    image_files = [f for f in os.listdir(image_dir) if f.endswith(('.jpg', '.png', '.jpeg'))]
    image_bases = [os.path.splitext(f)[0] for f in image_files]
    
    # Shuffle the list for a random split
    shuffle(image_bases)
    total_count = len(image_bases)
    
    current_index = 0
    print(f"Total files found: {total_count}")

    for split_name, ratio in SPLIT_RATIOS.items():
        # Calculate the number of files for the current split
        split_count = int(total_count * ratio) if split_name != 'test' else total_count - current_index
        
        # Select files for the current split
        split_files = image_bases[current_index : current_index + split_count]
        current_index += len(split_files)
        
        print(f"Splitting {split_name}: {len(split_files)} files ({ratio*100:.0f}%)")

        for base_name in split_files:
            # Find the original image file with its extension
            original_image_file = next((f for f in image_files if os.path.splitext(f)[0] == base_name), None)
            
            if original_image_file:
                # 1. Image Paths
                src_image_path = os.path.join(image_dir, original_image_file)
                dst_image_path = os.path.join(PROCESSED_DIR, split_name, 'images', original_image_file)
                
                # 2. Label Paths
                src_label_path = os.path.join(label_dir, base_name + '.txt')
                dst_label_path = os.path.join(PROCESSED_DIR, split_name, 'labels', base_name + '.txt')
                
                # Copy files
                shutil.copy(src_image_path, dst_image_path)
                
                # Only copy label if it exists (some images might be background samples)
                if os.path.exists(src_label_path):
                    shutil.copy(src_label_path, dst_label_path)
                
    print("\n✅ Dataset splitting complete!")

if __name__ == '__main__':
    create_dirs()
    split_data()