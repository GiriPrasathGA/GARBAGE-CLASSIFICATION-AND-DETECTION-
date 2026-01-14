import os

# Define the root directory where your labels are stored
# This is relative to the project root (GD_1)
LABEL_ROOT = 'data/processed' 
# List the label subfolders to be processed (train, valid, test)
LABEL_SUBFOLDERS = ['train/labels', 'valid/labels', 'test/labels']

def remove_duplicates_from_file(filepath):
    """
    Reads a YOLO label file, removes exact duplicate lines (labels), 
    and overwrites the file with unique, sorted entries.
    Ensures an integer is returned for calculation.
    """
    try:
        # 1. Read all lines
        with open(filepath, 'r') as f:
            lines = f.readlines()
        
        # 2. Filter duplicates using a set
        # Note: A set automatically handles exact string matches (exact duplicates)
        unique_lines = set(lines)
        
        # 3. Calculate removed count
        duplicates_removed = len(lines) - len(unique_lines)
        
        if duplicates_removed > 0:
            # 4. Write only the unique lines back to the file
            # Sorting helps normalize the file after cleaning
            with open(filepath, 'w') as f:
                f.writelines(sorted(list(unique_lines)))
            
            # Ensure return type is int
            return duplicates_removed 
        
        # 5. Explicitly return 0 if no duplicates were found
        return 0 
        
    except FileNotFoundError:
        # File doesn't exist (e.g., an image without any objects)
        print(f"Error: Label file not found at {filepath}. Skipping.")
        return 0
    except Exception as e:
        # Catch other read/write errors
        print(f"An error occurred processing {filepath}: {e}")
        return 0

def clean_all_labels(root, subfolders):
    """Iterates through all defined label subfolders and cleans each .txt file."""
    total_removed = 0
    print(f"Starting label cleaning in {os.path.join(os.getcwd(), root)}...")
    
    for subfolder in subfolders:
        label_dir = os.path.join(root, subfolder)
        
        if not os.path.isdir(label_dir):
            print(f"Warning: Label directory not found: {label_dir}")
            continue
            
        print(f"\nProcessing directory: {subfolder}")
        
        for filename in os.listdir(label_dir):
            if filename.endswith('.txt'):
                filepath = os.path.join(label_dir, filename)
                removed_count = remove_duplicates_from_file(filepath)
                total_removed += removed_count
                
                if removed_count > 0:
                    print(f"  Cleaned {filename}: Removed {removed_count} duplicate line(s).")
                    
    print(f"\n✅ Label cleaning complete. Total exact duplicates removed across all splits: {total_removed}")

if __name__ == '__main__':
    clean_all_labels(LABEL_ROOT, LABEL_SUBFOLDERS)