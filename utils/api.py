# Part of app.py or a new utils/api.py

RECYCLING_API_KEY = os.getenv('RECYCLING_API_KEY')

def get_nearby_centers(lat, lon, radius_km=5):
    """
    MOCK: Simulates a call to a local recycling center API (e.g., Google Places or a local municipal API).
    
    In a real implementation, this would:
    1. Construct a URL (e.g., Google Places Nearby Search).
    2. Add API key and parameters (lat, lon, radius, keyword='recycling center').
    3. Make a secure HTTP request (e.g., using requests library).
    4. Parse the JSON response.
    """
    
    if not RECYCLING_API_KEY:
        return [
            {'name': 'Mock Recycling Center A', 'address': '123 Mockingbird Lane', 'distance': '2.1 km'},
            {'name': 'Mock E-Waste Drop-off B', 'address': '456 Test Street', 'distance': '4.5 km'}
        ]
        
    # Real API integration code would go here
    # Example using Google Places API (Conceptual URL)
    # API_URL = f"https://maps.googleapis.com/maps/api/place/nearbysearch/json?location={lat},{lon}&radius={radius_km * 1000}&type=recycling_center&key={RECYCLING_API_KEY}"
    # response = requests.get(API_URL).json()
    # ... process results ...
    
    # For now, return mock data
    return [
        {'name': 'City Recycling Depot', 'address': '500 Main Street', 'distance': '3.2 km', 
         'gmaps_link': 'https://maps.google.com/?q=City+Recycling+Depot'},
        {'name': 'E-Waste Collection Point', 'address': '1000 Industrial Ave', 'distance': '6.8 km',
         'gmaps_link': 'https://maps.google.com/?q=E-Waste+Collection+Point'}
    ]

@app.route('/api/centers')
def api_centers():
    """Mock API endpoint for nearby centers."""
    lat = request.args.get('lat', 34.0522) # Default LA latitude
    lon = request.args.get('lon', -118.2437) # Default LA longitude
    
    centers = get_nearby_centers(lat, lon)
    return jsonify({'centers': centers})