import json
import math
import datetime
import os
import sys
import urllib.request
import urllib.error

# Try to import folium, handle if missing
try:
    import folium
except ImportError:
    print("Error: 'folium' library is required for map generation.")
    print("Please install it using: pip install folium")
    # We will continue to allow logic tests, but visualization will fail gracefully
    folium = None

class GPSProcessor:
    def __init__(self, max_speed_kmh=150.0, idle_speed_kmh=2.0):
        """
        Args:
            max_speed_kmh (float): Threshold above which a point is considered a jitter (noise).
            idle_speed_kmh (float): Threshold below which a point is considered idling.
        """
        self.MAX_SPEED_MPS = max_speed_kmh / 3.6  # Convert to meters/second
        self.IDLE_SPEED_MPS = idle_speed_kmh / 3.6
        self.R = 6371000  # Earth radius in meters

    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """Calculates distance between two lat/lon points in meters."""
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)

        a = math.sin(dphi / 2)**2 + \
            math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return self.R * c

    def parse_time(self, time_str):
        """Parses ISO 8601 timestamps."""
        # Handles '2025-11-13 01:15:16+00:00' format
        try:
            return datetime.datetime.fromisoformat(time_str)
        except ValueError:
            # Fallback for older python versions or slightly different formats
            # Removing timezone for simple calculation if standard parse fails
            return datetime.datetime.strptime(time_str.split('+')[0], "%Y-%m-%d %H:%M:%S")

    def process_route(self, raw_data):
        """
        Core logic to filter jitters and identify idling.
        
        Strategy:
        1. Sort by time.
        2. Iterate points. Maintain a 'last valid point'.
        3. Calculate speed from last valid point to current point.
        4. If speed > MAX_SPEED -> Jitter (Discard).
        5. If speed < IDLE_SPEED -> Valid + Idling.
        6. Otherwise -> Valid (Moving).
        """
        if not raw_data:
            return [], [], []

        # 1. Sort data by time
        sorted_data = sorted(raw_data, key=lambda x: self.parse_time(x['gpstime']))

        valid_route = []
        jitter_points = []
        idling_points = []

        # Initialize with the first point
        # We assume the first point is valid to start the chain
        if not sorted_data:
            return [], [], []

        last_valid = sorted_data[0]
        valid_route.append(last_valid)
        
        # Checking idling for the very first point is ambiguous, usually we skip or assume moving
        
        for i in range(1, len(sorted_data)):
            current = sorted_data[i]
            
            t1 = self.parse_time(last_valid['gpstime'])
            t2 = self.parse_time(current['gpstime'])
            time_delta = (t2 - t1).total_seconds()

            dist = self.haversine_distance(
                last_valid['lat'], last_valid['lon'],
                current['lat'], current['lon']
            )

            # Edge case: Duplicate timestamps or zero time difference
            if time_delta == 0:
                # If distance is also 0, it's a duplicate, treat as valid/idling
                if dist == 0:
                    continue # Skip duplicate
                else:
                    # Instant teleportation -> Jitter
                    jitter_points.append(current)
                    continue

            speed = dist / time_delta

            # Logic Check
            if speed > self.MAX_SPEED_MPS:
                # Jitter Detected
                # The point moved too fast to be physically possible
                jitter_points.append(current)
                # Do NOT update last_valid
            else:
                # Valid Point
                if speed < self.IDLE_SPEED_MPS:
                    # Moving very slowly or stationary -> Idling
                    idling_points.append(current)
                
                valid_route.append(current)
                last_valid = current

        return valid_route, jitter_points, idling_points

    def visualize(self, valid_route, jitter_points, idling_points, output_file="route_map.html"):
        """Generates a Leaflet map using Folium."""
        if not folium:
            print("Skipping visualization (folium not installed).")
            return

        if not valid_route and not jitter_points:
            print("No data to plot.")
            return

        # Center map on the first available point
        start_pt = valid_route[0] if valid_route else jitter_points[0]
        m = folium.Map(location=[start_pt['lat'], start_pt['lon']], zoom_start=15)

        # 1. Plot Valid Route (Blue Line)
        valid_coords = [(p['lat'], p['lon']) for p in valid_route]
        if valid_coords:
            folium.PolyLine(
                valid_coords, 
                color="blue", 
                weight=4, 
                opacity=0.8, 
                tooltip="Smoothed Route"
            ).add_to(m)

        # 2. Plot Jitters (Red Markers/Dots)
        for pt in jitter_points:
            folium.CircleMarker(
                location=[pt['lat'], pt['lon']],
                radius=3,
                color="red",
                fill=True,
                fill_color="red",
                tooltip=f"Jitter (Removed): {pt['gpstime']}"
            ).add_to(m)

        # 3. Plot Idling Points (Orange Markers)
        for pt in idling_points:
            folium.CircleMarker(
                location=[pt['lat'], pt['lon']],
                radius=4,
                color="orange",
                fill=True,
                fill_color="yellow",
                tooltip=f"Idling: {pt['gpstime']}"
            ).add_to(m)

        m.save(output_file)
        print(f"Map successfully saved to: {os.path.abspath(output_file)}")

# ---------------------------------------------------------
# Test & Execution Logic
# ---------------------------------------------------------

def get_internal_test_data():
    """Returns a sample dataset with deliberate noise and idling."""
    return [
        {"id": "1", "gpstime": "2025-11-13 01:15:00+00:00", "lat": 19.459100, "lon": 72.885100}, # Start
        {"id": "2", "gpstime": "2025-11-13 01:15:10+00:00", "lat": 19.459150, "lon": 72.885150}, # Normal move
        {"id": "3", "gpstime": "2025-11-13 01:15:20+00:00", "lat": 19.469150, "lon": 72.985150}, # JITTER (Huge jump in 10s)
        {"id": "4", "gpstime": "2025-11-13 01:15:30+00:00", "lat": 19.459200, "lon": 72.885200}, # Back to normal path
        {"id": "5", "gpstime": "2025-11-13 01:16:30+00:00", "lat": 19.459205, "lon": 72.885205}, # IDLE (1 min later, almost same spot)
        {"id": "6", "gpstime": "2025-11-13 01:17:30+00:00", "lat": 19.459210, "lon": 72.885210}, # IDLE continues
        {"id": "7", "gpstime": "2025-11-13 01:18:00+00:00", "lat": 19.461000, "lon": 72.887000}, # Moving again
    ]

def fetch_data_from_source(source):
    """
    Fetches JSON data from either a URL or a local file path.
    """
    # 1. Handle URL
    if source.lower().startswith('http://') or source.lower().startswith('https://'):
        print(f"Fetching data from API/URL: {source}...")
        try:
            with urllib.request.urlopen(source) as response:
                if response.status != 200:
                    print(f"Error: Server returned status {response.status}")
                    return []
                return json.loads(response.read().decode())
        except urllib.error.URLError as e:
            print(f"Network Error: {e.reason}")
            return []
        except json.JSONDecodeError:
            print("Error: Invalid JSON received from URL.")
            return []
    
    # 2. Handle File Path
    else:
        print(f"Reading local file: {source}...")
        if not os.path.exists(source):
            print(f"Error: File not found at {source}")
            return []
        try:
            with open(source, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading file: {e}")
            return []

def main():
    processor = GPSProcessor()

    print("--- GPS Route Processor ---")
    print("1. Run Internal Test")
    print("2. Provide Data Source (File Path OR API URL)")
    
    choice = input("Select option (1/2): ").strip()

    data = []
    
    if choice == '1':
        print("\nRunning internal simulation...")
        data = get_internal_test_data()
    elif choice == '2':
        source = input("Enter full file path OR URL (http/https): ").strip()
        data = fetch_data_from_source(source)
    else:
        print("Invalid choice.")
        return

    if not data:
        print("No valid data loaded. Exiting.")
        return

    print(f"\nProcessing {len(data)} points...")
    valid, jitter, idle = processor.process_route(data)

    print(f"Total Points: {len(data)}")
    print(f"Valid Points: {len(valid)} (Smoothed Route)")
    print(f"Jitter Points: {len(jitter)} (Removed)")
    print(f"Idling Points: {len(idle)} (Marked)")

    processor.visualize(valid, jitter, idle)

if __name__ == "__main__":
    main()