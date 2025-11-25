# MEETING SCHEDULER



1. ## AI MODEL DECLARATION 

* Model Used: Gemini 2.0 Flash 
* Usage Strategy: Used AI to generate the helper functions for time conversion (HH:MM to minutes), the interval merging logic, and the internal test case data.



## 2\. DEPENDENCIES 

* This solution utilizes the Python Standard Library only. No external packages are required.
* Runtime: Python 3.6+ External Packages: None (No requirements.txt needed)



## 3\. APPROACH \& LOGIC

## 

##### Algorithm: Merge Intervals (Consolidated Timeline) 

The problem asks for a time window where all participants are available. Instead of checking every minute, we treat the collective "busy time" as a single timeline.



1. Normalization: Convert all HH:MM times into "minutes from start of day" (0-1440) for easy integer comparison.
   
2. Collection: Gather all busy intervals from every participant into a single list.
   
3. Sorting: Sort this combined list by start time.
   
4. Merging: Iterate through the sorted intervals. If an interval overlaps with or touches the previous one, merge them. This creates a simplified list of "Blocked" time ranges.
   
5. Gap Detection: Iterate through the merged "Blocked" ranges. The space between the end of one block and the start of the next (within 09:00-17:00) is a "Free Slot". If this gap >= D (duration), we have found a solution.



##### Why this approach?



* Efficiency: It avoids the N^2 complexity of comparing every person against every other person.



* Scalability: Sorting takes O(N log N), which is very fast even for thousands of intervals.



* Simplicity: It reduces the problem to a standard "Merge Intervals" LeetCode-style problem.

## 

## 4\. HOW TO RUN (MAC/LINUX)



Prerequisites Ensure Python 3 is installed: python3 --version



Execution To run the interactive scheduler: python3 meeting_scheduler.py



To run the internal automated test: python3 meeting_scheduler.py --test



Usage Select Option 2 for manual input. Enter the data following the exact format: \[People Count] \[Duration] \[Number of Intervals for P1] \[Start] \[End] ...



Example Input: 2 60 2 09:00 10:00 12:00 13:00 2 11:00 12:30 15:00 16:00



## 5\. COMPLEXITY ANALYSIS



#### Time Complexity: O(N log N)



* N is the total number of busy intervals across all participants.



* The dominant operation is sorting the combined list of intervals, which takes O(N log N).



* The linear scan to merge intervals and find gaps takes O(N).



* Total: O(N log N).

#### 

#### Space Complexity: O(N)



* We create a new list to store the merged intervals.



* In the worst case (no overlapping intervals), the merged list size is proportional to the input size N.
