# GPS Route Optimizer \& Visualizer





## 1\. AI Model Declaration

* Model Used: Gemini 2.0 Flash



* Usage Strategy: Used AI to generate the Haversine distance formula, the Folium map integration code, and the logic for reading data from URLs.



## 2\. Dependencies

The solution is built on Python 3 and requires the Folium library for map generation.



requirements.txt content:

folium



Installation Command:

pip install folium



## 3\. Approach \& Logic

##### Algorithm: Time-Ordered Speed Heuristic Filtering

The core logic processes GPS pings as a time-series stream to identify physical anomalies (jitters) and stationary states (idling).



1. Data Normalization: The input data is first sorted by timestamp to ensure chronological processing.
2. Geospatial Calculation: We use the Haversine Formula to calculate the precise great-circle distance between coordinates, accounting for the Earth's curvature.
3. Jitter Detection (Noise Removal):



* We calculate the speed required to travel from the last valid point to the current point.
* Logic: If Speed > 150 km/h (configurable), the point is flagged as a Jitter. This eliminates points that would require physically impossible velocities (e.g., GPS drift jumping 5km in 1 second).
* These points are excluded from the path calculations to prevent skewing future speed checks.



4\. Idling Detection:



* Logic: If a valid point has a speed close to zero (Speed < 2 km/h) relative to the previous point, it is marked as Idling.



5\. Visualization: The processed data is mapped using Leaflet (via Folium), drawing a smoothed blue line for the valid route, red dots for removed jitters, and orange markers for idling spots.



##### Why this approach?

* Robustness: Unlike simple distance filtering, speed-based filtering adapts to the time delta. A 100-meter jump is valid if it takes 10 seconds, but invalid if it takes 0.1 seconds.



* O(N) Efficiency: The solution processes the stream in a single linear pass after sorting, making it suitable for large datasets.



* Visual Verification: The requirement to "ensure the trajectory appears smooth" is best validated visually; the Folium map provides immediate confirmation.



## 4\. How to Run (Mac/Linux)

Step 1: Install Dependencies

Open your terminal and run: pip3 install folium



Step 2: Execute the Code

Run the processor script: python3 gps_processor.py



Step 3: Usage

The program will prompt you to choose a data source:



1. Internal Test: Select 1 to run a built-in simulation with hardcoded jitter and idling points.
2. Custom Data: Select 2 to provide a data source. You can paste:



* A local file path (e.g., /Users/name/data/gps.json)



* A remote API URL (e.g., https://api.example.com/gps\_data.json)



Step 4: View Output

The script will generate an HTML file in the same directory. Open it with:



* MacOS: open route_map.html



* Linux: xdg-open route_map.html



## 5\. Complexity Analysis

#### Time Complexity: O(N log N)

* Sorting: The most expensive operation is sorting the input list by timestamp, which takes O(N log N) (where N is the number of GPS pings).



* Processing: The iterative loop to calculate speeds and filter points runs in O(N).



* Visualization: Generating the map points is O(N).



Total: O(N log N) due to the sort. (If data is guaranteed sorted, it becomes O(N)).



#### Space Complexity: O(N)

* We maintain separate lists for valid\_route, jitter\_points, and idling\_points.



* In the worst-case scenario (e.g., all points are valid), we store a copy of the original dataset in memory.



* The space required grows linearly with the input size.
