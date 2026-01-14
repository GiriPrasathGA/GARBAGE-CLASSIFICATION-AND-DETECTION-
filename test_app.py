import pytest
from app import app
from utils.inference import predict_image
import os

# Create a mock image file for testing
DUMMY_IMAGE_PATH = 'test_dummy.jpg'
if not os.path.exists(DUMMY_IMAGE_PATH):
    # Minimal black image (3x3 pixels, RGB)
    from PIL import Image
    Image.new('RGB', (3, 3), color='black').save(DUMMY_IMAGE_PATH)


@pytest.fixture
def client():
    """Configures the Flask test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

# --- Inference Tests ---

def test_predict_image_returns_correct_keys():
    """Test that the core prediction function returns expected dictionary keys."""
    try:
        results = predict_image(DUMMY_IMAGE_PATH)
        # Even if no object is detected, it should return an empty list
        assert isinstance(results, list)
        
        if results:
            # Check the keys of the first prediction result
            expected_keys = ['box', 'class_id', 'class_name', 'confidence', 'disposal_advice']
            assert all(key in results[0] for key in expected_keys)
            assert isinstance(results[0]['confidence'], float)
    except Exception as e:
        # If the model fails to load, this test will fail. 
        # This confirms model loading is functional.
        assert False, f"Inference test failed due to model/library error: {e}"


# --- Flask Route Tests ---

def test_homepage(client):
    """Test the homepage route (/) returns a 200 status code."""
    response = client.get('/')
    assert response.status_code == 200
    assert b"AI Waste Assistant" in response.data

def test_upload_get(client):
    """Test the GET method for /upload."""
    response = client.get('/upload')
    assert response.status_code == 200
    assert b"Upload Waste Image for Analysis" in response.data

def test_api_detect_no_file(client):
    """Test the API route returns a 400 when no file is provided."""
    response = client.post('/api/detect')
    assert response.status_code == 400
    assert b"No file part in the request" in response.data

def test_webcam_route(client):
    """Test the /webcam route."""
    response = client.get('/webcam')
    assert response.status_code == 200
    assert b"Live Webcam Detection" in response.data
    
# Clean up dummy image after all tests (optional)
# os.remove(DUMMY_IMAGE_PATH)