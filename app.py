import os
import time
import cv2
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, jsonify, Response
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import core logic from utils/inference.py
from utils.inference import (
    load_model, 
    predict_image, 
    draw_boxes_on_image, 
    predict_frame,
    PROJECT_CLASSES # Now importing the new 7 classes
)

app = Flask(__name__)

# --- Configuration ---
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB limit
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# --- Mock Data for Dashboard (Reflecting New 7 Classes) ---
# NOTE: The keys must be lowercase to match the display in the dashboard template
MOCK_DASHBOARD_DATA = {
    'total_uploads': 500,
    'waste_breakdown': [
        {'type': 'plastic', 'count': 150},
        {'type': 'paper', 'count': 100},
        {'type': 'glass', 'count': 70},
        {'type': 'cardboard', 'count': 50},
        {'type': 'metal', 'count': 30},
        {'type': 'biological', 'count': 80}, # Renamed from 'Organic'
        {'type': 'trash', 'count': 20}      # Renamed from 'Miscellaneous'
    ]
}
# NOTE: 'Electronics' and 'Miscellaneous' were mapped to 'biological' and 'trash' 
# to match your new YAML file, keeping the count structure the same for mock purposes.

# --- Mock Recycling Centers API (Step 10 Integration) ---
RECYCLING_API_KEY = os.getenv('RECYCLING_API_KEY')

def get_nearby_centers(lat, lon, radius_km=5):
    """MOCK: Simulates a call to a local recycling center API."""
    return [
        {'name': 'City Recycling Depot (All Types)', 'address': '500 Main Street', 'distance': '3.2 km', 
         'gmaps_link': 'http://googleusercontent.com/maps.google.com/6'},
        {'name': 'Composting & Metal Scraps', 'address': '1000 Industrial Ave', 'distance': '6.8 km',
         'gmaps_link': 'http://googleusercontent.com/maps.google.com/7'}
    ]

# --- Utility Function for Webcam Streaming (Step 9) ---
def generate_stream():
    """Video streaming generator function for /stream route."""
    # Use camera index 0 as the default, which is usually the primary built-in webcam.
    # The previous code used '1', which is often a secondary camera or fails on laptops.
    cap = cv2.VideoCapture(0) 
    
    # Optional: Set a smaller resolution for better CPU/GPU performance on streaming
    # cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    # cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    if not cap.isOpened():
        print("Error: Could not open video stream. Trying camera 1...")
        cap = cv2.VideoCapture(1)
        if not cap.isOpened():
            print("Error: Camera 1 also failed.")
            return 
        
    try:
        load_model()
    except Exception as e:
        print(f"Model load failed for streaming: {e}")
        return
        
    # Target 15 FPS for streaming
    frame_rate = 15
    prev_time = time.time()
    
    while True:
        current_time = time.time()
        # Frame skipping logic
        if (current_time - prev_time) < (1.0 / frame_rate):
            time.sleep(1.0 / frame_rate - (current_time - prev_time))
            continue
        prev_time = current_time
        
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to grab frame.")
            break

        try:
            # Run detection; ignore JSON predictions, use the plotted frame
            _, frame_with_boxes = predict_frame(frame) 
            
            # Encode the frame to JPEG
            ret, buffer = cv2.imencode('.jpg', frame_with_boxes)
            if not ret:
                continue
                
            frame_bytes = buffer.tobytes()

            # Yield the frame as a multipart/x-mixed-replace part
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        except Exception as e:
            print(f"Error during frame processing: {e}")
            continue

    cap.release()


# --- Routes ---

@app.route('/')
def index():
    """Homepage route."""
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Image upload and prediction route."""
    predictions = None
    output_image_url = None
    
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
            
        file = request.files['file']
        
        if file.filename == '':
            return redirect(request.url)
            
        if file:
            # Save the file temporarily
            filename = secure_filename(file.filename)
            unique_filename = f"{int(time.time())}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            
            try:
                # 1. Run inference & Get predictions
                predictions = predict_image(filepath)
                
                # 2. Draw boxes on the image (by re-running the plot logic)
                img_with_boxes_np = draw_boxes_on_image(filepath, None)
                
                # 3. Save the output image
                output_filename = 'detected_' + unique_filename
                output_filepath = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
                
                cv2.imwrite(output_filepath, img_with_boxes_np)
                output_image_url = url_for('static', filename=f'uploads/{output_filename}')

                # 4. Clean up the original uploaded file
                os.remove(filepath)
                
            except Exception as e:
                print(f"Prediction failed: {e}")
                predictions = [{'error': str(e)}]

    mock_centers = get_nearby_centers(lat=0, lon=0) 
    
    return render_template('upload.html', 
                           predictions=predictions, 
                           output_image_url=output_image_url,
                           mock_centers=mock_centers)

@app.route('/webcam')
def webcam():
    """Webcam streaming page."""
    return render_template('webcam.html')

@app.route('/stream')
def stream():
    """Server-sent frames for live detection."""
    return Response(generate_stream(), 
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/detect', methods=['POST'])
def api_detect():
    """POST API for single-image detection."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in the request'}), 400
        
    file = request.files['file']
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'api_' + filename)
        
        try:
            file.save(filepath)
            predictions = predict_image(filepath)
            os.remove(filepath) # Clean up temp file
            
            return jsonify({'status': 'success', 'predictions': predictions})
            
        except Exception as e:
            return jsonify({'error': f'Prediction failed: {str(e)}'}), 500
            
    return jsonify({'error': 'Unknown error'}), 500

@app.route('/dashboard')
def dashboard():
    """Aggregated stats page (mock data)."""
    return render_template('dashboard.html', data=MOCK_DASHBOARD_DATA, classes=PROJECT_CLASSES)


# --- Application Startup ---
if __name__ == '__main__':
    try:
        # Pre-load model on startup
        load_model()
        os.makedirs('static/uploads', exist_ok=True) 
    except Exception as e:
        print(f"FATAL: Model loading failed at startup. Error: {e}")
        exit(1)
        
    app.run(host='0.0.0.0', port=5000, debug=True)