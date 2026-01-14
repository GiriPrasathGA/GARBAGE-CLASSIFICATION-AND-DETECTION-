import os
from ultralytics import YOLO
import numpy as np
import cv2

# --- CONFIGURATION ---
# Path to your custom-trained model weights (Ensure this file exists in models/)
# Example name after training: waste_detector_v8.pt
WEIGHTS_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'waste_detector_best.pt') 

# --- PROJECT CLASSES (Must match waste.yaml exactly) ---
PROJECT_CLASSES = ['biological', 'cardboard', 'glass', 'metal', 'paper', 'plastic', 'trash']

# --- DISPOSAL ADVICE (Tailored to the New 7 Classes) ---
DISPOSAL_ADVICE = {
    'biological': "Place in the **Compost or Green Bin**. Ensure no plastic contamination.",
    'cardboard': "Flatten and place in the **Cardboard/Paper** recycling bin.",
    'glass': "Rinse and place in the **Glass** recycling bin. Handle broken items carefully!",
    'metal': "Rinse and place in the **Metal** recycling bin (e.g., aluminum cans).",
    'paper': "Ensure clean and place in the **Paper** recycling bin.",
    'plastic': "Rinse and place in the **Plastic** recycling bin.",
    'trash': "This item is non-recyclable. Place in the **General Waste/Trash** bin."
}

MODEL = None # Global model instance
# Set a universal confidence threshold
CONFIDENCE_THRESHOLD = 0.4

def load_model():
    """Load the YOLO model globally."""
    global MODEL
    if MODEL is None:
        try:
            # Load custom model
            MODEL = YOLO(WEIGHTS_PATH, task='detect') 
            print(f"✅ Custom YOLO Model loaded from {WEIGHTS_PATH} on device: {MODEL.device}")
        except Exception as e:
            print(f"❌ Error loading CUSTOM YOLO model. Ensure '{os.path.basename(WEIGHTS_PATH)}' is in models/. Error: {e}")
            raise

def get_disposal_info(project_class_name):
    """Returns disposal advice based on the detected project class name."""
    # Defaulting to 'trash' if class is somehow missed (which shouldn't happen with trained model)
    advice = DISPOSAL_ADVICE.get(project_class_name, DISPOSAL_ADVICE['trash'])
    return advice

def process_results(results):
    """Parses YOLO results and formats them for the Flask app."""
    if not results or not results[0].boxes.data.numel():
        return []
        
    result = results[0]
    predictions = []
    
    # boxes.data structure: [x_min, y_min, x_max, y_max, confidence, class_id]
    boxes_data = result.boxes.data.cpu().numpy()
    
    for box_data in boxes_data:
        x_min, y_min, x_max, y_max, conf, cls = box_data
        
        class_id = int(cls)
        
        try:
            # Use the class names stored natively within the model weights
            project_class_name = result.names[class_id]
        except (IndexError, AttributeError):
            project_class_name = "trash" # Fallback

        disposal_advice = get_disposal_info(project_class_name)

        predictions.append({
            'box': [int(x_min), int(y_min), int(x_max), int(y_max)],
            'class_name': project_class_name, 
            'confidence': float(conf),
            'disposal_advice': disposal_advice
        })
    
    return predictions

def run_inference(source, conf_threshold=CONFIDENCE_THRESHOLD):
    """Generic function to run prediction on an image path or a numpy frame."""
    if MODEL is None:
        load_model()
    
    # Run prediction using the specified confidence threshold
    return MODEL(source, verbose=False, conf=conf_threshold)

def predict_image(image_path):
    """Runs prediction on an image file (e.g., /upload)."""
    results = run_inference(image_path, conf_threshold=CONFIDENCE_THRESHOLD)
    return process_results(results)

def predict_frame(frame: np.ndarray):
    """Runs prediction on an OpenCV frame (e.g., /stream)."""
    results = run_inference(frame, conf_threshold=CONFIDENCE_THRESHOLD)
    
    # Returns JSON data for processing and the plotted frame for display
    return process_results(results), results[0].plot()

def draw_boxes_on_image(image_path, predictions):
    """Draws boxes by running prediction and using the model's built-in plot function."""
    results = run_inference(image_path, conf_threshold=CONFIDENCE_THRESHOLD)
    
    # Get the image as a NumPy array with boxes drawn
    img_with_boxes = results[0].plot() 
    
    return img_with_boxes