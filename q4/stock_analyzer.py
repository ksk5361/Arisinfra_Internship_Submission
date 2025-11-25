import cv2
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime
import sys
import os

class StockChartAnalyzer:
    def __init__(self):
        self.time_series_data = [] # List of (timestamp, price)
        self.model = None
        self.min_val = 0
        self.max_val = 0
        self.start_date = None
        self.end_date = None

    def parse_date(self, date_str):
        """Parses date string to datetime object."""
        formats = ["%Y-%m-%d %H:%M", "%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"]
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        # If formats fail, return None to handle gracefully
        return None

    def extract_trend_from_image(self, image_path):
        """
        Uses Computer Vision to convert the graph image into numerical data.
        """
        if not os.path.exists(image_path):
            print(f"Error: File {image_path} not found.")
            return False

        # 1. Load Image
        img = cv2.imread(image_path)
        if img is None:
            print("Error: Could not decode image.")
            return False

        # 2. Preprocessing: Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 3. Graph Extraction (Thresholding)
        # We assume the graph line is dark on light background. Invert so line is bright.
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
        
        # 4. Extract (x, y) coordinates
        height, width = thresh.shape
        raw_points = []

        # Iterate through columns (X-axis) to find the graph line
        for x in range(width):
            col = thresh[:, x]
            y_indices = np.where(col > 0)[0]
            
            if len(y_indices) > 0:
                # Average Y position for this column
                avg_y = np.mean(y_indices)
                # Flip Y because image origin (0,0) is top-left, but graph origin is bottom-left
                corrected_y = height - avg_y 
                raw_points.append((x, corrected_y))

        if not raw_points:
            print("Error: No graph line detected. Ensure high contrast.")
            return False

        self.raw_pixels = np.array(raw_points)
        return True

    def calibrate_and_process(self, start_date_str, end_date_str, min_price, max_price):
        """
        Maps pixel coordinates to real Time and Price values and trains the model.
        """
        self.start_date = self.parse_date(start_date_str)
        self.end_date = self.parse_date(end_date_str)
        
        if not self.start_date or not self.end_date:
            raise ValueError("Invalid Date Format in Calibration")

        self.min_val = float(min_price)
        self.max_val = float(max_price)

        start_ts = self.start_date.timestamp()
        end_ts = self.end_date.timestamp()
        
        # Pixel ranges
        min_x_pixel = np.min(self.raw_pixels[:, 0])
        max_x_pixel = np.max(self.raw_pixels[:, 0])
        min_y_pixel = np.min(self.raw_pixels[:, 1])
        max_y_pixel = np.max(self.raw_pixels[:, 1])

        self.time_series_data = []
        
        for px, py in self.raw_pixels:
            # Linear Interpolation for X (Time)
            x_norm = (px - min_x_pixel) / (max_x_pixel - min_x_pixel) if max_x_pixel != min_x_pixel else 0
            timestamp = start_ts + x_norm * (end_ts - start_ts)

            # Linear Interpolation for Y (Price)
            y_norm = (py - min_y_pixel) / (max_y_pixel - min_y_pixel) if max_y_pixel != min_y_pixel else 0
            price = self.min_val + y_norm * (self.max_val - self.min_val)

            self.time_series_data.append([timestamp, price])

        self.time_series_data = np.array(self.time_series_data)
        
        # Train Prediction Model (Linear Regression)
        X = self.time_series_data[:, 0].reshape(-1, 1)
        y = self.time_series_data[:, 1]
        self.model = LinearRegression()
        self.model.fit(X, y)

    def get_price(self, date_str, is_future=False):
        """
        Returns estimated price for historical dates or predicted price for future dates.
        """
        target_date = self.parse_date(date_str)
        if not target_date:
            return "Invalid Date Format"
        
        target_ts = target_date.timestamp()

        if is_future:
            # Prediction using Linear Regression
            if self.model is None:
                return "Model not trained"
            prediction = self.model.predict([[target_ts]])
            return round(prediction[0], 2)
        else:
            # Interpolation from existing data
            timestamps = self.time_series_data[:, 0]
            prices = self.time_series_data[:, 1]
            
            # Simple boundary check logic
            if target_ts < timestamps[0] or target_ts > timestamps[-1]:
                 # If query is slightly out of bounds but not "future", we just clamp or extrapolate
                 # For this specific requirement, we'll try to interpolate strictly
                 pass 

            estimated_price = np.interp(target_ts, timestamps, prices)
            return round(estimated_price, 2)

def main():
    analyzer = StockChartAnalyzer()

    # --- INPUT SECTION ---
    
    # 1. Image Input
    img_path = input("Enter image path (e.g., chart.png): ").strip()
    success = analyzer.extract_trend_from_image(img_path)
    if not success:
        return

    # Note: Calibration is strictly necessary to map pixels to values.
    # If your problem statement implies these are fixed (e.g., always 0-100), 
    # you can hardcode them here. Otherwise, we must ask.
    # print("\n[System] Calibrating Graph Axes...")
    try:
        s_date = input("Graph Start Date (YYYY-MM-DD): ").strip()
        e_date = input("Graph End Date (YYYY-MM-DD): ").strip()
        min_p = input("Min Price (Y-axis bottom): ").strip()
        max_p = input("Max Price (Y-axis top): ").strip()
        
        analyzer.calibrate_and_process(s_date, e_date, min_p, max_p)
    except Exception as e:
        print(f"Calibration Error: {e}")
        return

    # 2. Query Inputs (Timestamps)
    t_query = input("Enter T_query (YYYY-MM-DD HH:MM): ").strip()
    t_future = input("Enter T_future (YYYY-MM-DD HH:MM): ").strip()

    # --- OUTPUT SECTION ---
    
    # 1. Calculate Historical Price
    price_query = analyzer.get_price(t_query, is_future=False)
    
    # 2. Predict Future Price
    price_future = analyzer.get_price(t_future, is_future=True)

    # Output Formatting
    print("-" * 30)
    print(f"Price at {t_query} : {price_query}")
    print(f"Predicted price at {t_future}: {price_future}")
    print("-" * 30)

if __name__ == "__main__":
    main()