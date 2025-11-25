# STOCK CHART ANALYZER \& PREDICTOR

## 

## 1\. AI MODEL DECLARATION

* Model Used: Gemini 2.0 Flash
* Usage Strategy: Used AI to generate the Computer Vision logic (OpenCV thresholding) for extracting the graph line from pixels and to implement the Linear Regression model using Scikit-Learn.



## 2\. DEPENDENCIES

This solution requires OpenCV for image processing, Numpy for array manipulation, and Scikit-Learn for prediction.



requirements.txt content:

opencv-python

numpy

scikit-learn



Installation Command:

pip install opencv-python numpy scikit-learn



## 3\. APPROACH \& LOGIC



##### Algorithm: Pixel-to-Data Mapping \& Linear Regression

1\. Image Ingestion: The script reads the chart image using OpenCV.

2\. Trend Extraction (CV):

   - Converts the image to grayscale.

   - Applies a binary threshold to separate the dark graph line from the light background.

   - Scans every column (X-axis pixel) to find the location of the graph line (Y-axis pixel). This creates a "Pixel Path".

3\. Calibration:

   - The user inputs the Start Date, End Date, Min Price, and Max Price shown on the chart axes.

   - The script maps the Pixel Path to real Dates and Prices using linear interpolation.

4\. Lookup (Historical): Uses standard linear interpolation (np.interp) to find the price for a date that falls between two extracted data points.

5\. Prediction (Future): Fits a Linear Regression model to the extracted time-series data to project the trend line into the future.



##### Why this approach?

\- Flexibility: It works on almost any standard line chart regardless of font or grid style, as it extracts the visual trend line directly.

\- Accuracy: Interpolation ensures precise lookups between pixels.



## 4\. HOW TO RUN (MAC/LINUX)



##### Prerequisites

Install the required libraries:

pip install opencv-python numpy scikit-learn



##### Execution

Run the analyzer:

python3 stock\_analyzer.py



### Usage

##### Step 1: Image Loading



* Prompt: Enter image path



* Action: Enter the exact filename of your chart (e.g., chart.png).



##### Step 2: Axis Calibration



* Enter the boundary values shown on the chart's axes to calibrate the scale:



* Start Date: Date at the far left of the X-axis (YYYY-MM-DD).



* End Date: Date at the far right of the X-axis (YYYY-MM-DD).



* Min Price: Lowest value on the Y-axis.



* Max Price: Highest value on the Y-axis.



##### Step 3: Timestamps



* T\_query (Historical): Enter a date inside the chart range to estimate that day's price.



* T\_future (Prediction): Enter a date after the chart range to forecast the price trend.



##### Output



* The script prints two lines:



* Price at \[Date]: Estimated from the image pixels.



* Predicted price at \[Date]: Projected trend value.



##### Tips



* Use YYYY-MM-DD for calibration dates.



* Use YYYY-MM-DD HH:MM for query timestamps.



* Ensure the chart image has a clear, dark trend line.



## 5\. COMPLEXITY ANALYSIS



##### Time Complexity: O(W)

\- W is the width of the image in pixels.

\- We iterate through the image columns once to find the trend line.

\- Lookup and Prediction are O(1) mathematical operations.



##### Space Complexity: O(W)

\- We store an array of extracted points corresponding to the width of the image.

