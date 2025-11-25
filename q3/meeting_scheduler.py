import sys

def time_to_minutes(t_str):
    """Converts HH:MM string to minutes since 00:00."""
    h, m = map(int, t_str.split(':'))
    return h * 60 + m

def minutes_to_time(mins):
    """Converts minutes since 00:00 to HH:MM string."""
    h = mins // 60
    m = mins % 60
    return f"{h:02d}:{m:02d}"

class MeetingScheduler:
    def __init__(self):
        # Working window constants (09:00 to 17:00)
        self.WORK_START = time_to_minutes("09:00")
        self.WORK_END = time_to_minutes("17:00")

    def find_earliest_slot(self, busy_intervals, duration_needed, return_all=False):
        """
        Finds the earliest time slot where ALL participants are free.
        
        Algorithm:
        1. Collect all busy intervals from all participants.
        2. Sort intervals by start time.
        3. Merge overlapping intervals to create a consolidated "Busy Timeline".
        4. The gaps in the "Busy Timeline" are the "Free Slots".
        5. Check if any free slot >= duration_needed.
        """
        
        # 1. Sort all busy intervals by start time
        if not busy_intervals:
            # Everyone is free all day
            if (self.WORK_END - self.WORK_START) >= duration_needed:
                end_time = self.WORK_START + duration_needed
                return f"{minutes_to_time(self.WORK_START)} {minutes_to_time(end_time)}"
            else:
                return "NONE"

        busy_intervals.sort(key=lambda x: x[0])

        # 2. Merge overlapping intervals
        merged_busy = []
        if busy_intervals:
            curr_start, curr_end = busy_intervals[0]
            
            for i in range(1, len(busy_intervals)):
                next_start, next_end = busy_intervals[i]
                
                if next_start < curr_end:
                    # Overlap or adjacent: extend current end
                    curr_end = max(curr_end, next_end)
                else:
                    # No overlap: push current and start new
                    merged_busy.append((curr_start, curr_end))
                    curr_start, curr_end = next_start, next_end
            
            merged_busy.append((curr_start, curr_end))

        # 3. Find gaps (Free time)
        # We start checking availability from the beginning of the work day
        available_start = self.WORK_START
        found_slots = []

        for b_start, b_end in merged_busy:
            # Clamp busy intervals to work window (just in case)
            b_start = max(b_start, self.WORK_START)
            b_end = min(b_end, self.WORK_END)

            # Check gap before this busy block
            if b_start > available_start:
                gap_duration = b_start - available_start
                if gap_duration >= duration_needed:
                    # Found a valid slot!
                    slot_end = available_start + duration_needed
                    result = f"{minutes_to_time(available_start)} {minutes_to_time(slot_end)}"
                    if not return_all:
                        return result
                    found_slots.append(result)
            
            # Move availability pointer to end of current busy block
            available_start = max(available_start, b_end)

        # 4. Check gap after the last busy block until end of work day
        if available_start < self.WORK_END:
            gap_duration = self.WORK_END - available_start
            if gap_duration >= duration_needed:
                slot_end = available_start + duration_needed
                result = f"{minutes_to_time(available_start)} {minutes_to_time(slot_end)}"
                if not return_all:
                    return result
                found_slots.append(result)

        if return_all and found_slots:
            return found_slots
        
        return "NONE"

# ---------------------------------------------------------
# Test & Execution Logic
# ---------------------------------------------------------

def run_internal_test():
    scheduler = MeetingScheduler()
    print("--- Running Internal Test Case ---")
    
    # Input: 2 People, 60 mins duration
    P, D = 2, 60
    
    # Person 1 Busy: 09:00-10:00, 12:00-13:00
    p1_busy = [
        (time_to_minutes("09:00"), time_to_minutes("10:00")),
        (time_to_minutes("12:00"), time_to_minutes("13:00"))
    ]
    
    # Person 2 Busy: 11:00-12:30, 15:00-16:00
    p2_busy = [
        (time_to_minutes("11:00"), time_to_minutes("12:30")),
        (time_to_minutes("15:00"), time_to_minutes("16:00"))
    ]
    
    all_busy = p1_busy + p2_busy
    
    print(f"People: {P}, Duration: {D} mins")
    print(f"P1 Busy: {p1_busy}")
    print(f"P2 Busy: {p2_busy}")
    
    result = scheduler.find_earliest_slot(all_busy, D)
    print(f"\nCalculated Output: {result}")
    print(f"Expected Output:   10:00 11:00")
    
    if result == "10:00 11:00":
        print("✅ TEST PASSED")
    else:
        print("❌ TEST FAILED")

    # Bonus: Show multiple slots logic
    print("\n[Bonus] Finding ALL candidate slots:")
    all_slots = scheduler.find_earliest_slot(all_busy, D, return_all=True)
    print(f"Candidates: {all_slots}")

def run_user_input():
    scheduler = MeetingScheduler()
    print("\n--- Enter Data (Follow Format: P D, then Intervals) ---")
    print("Example:")
    print("2 60")
    print("2")
    print("09:00 10:00")
    print("12:00 13:00")
    print("2")
    print("11:00 12:30")
    print("15:00 16:00")
    print("-------------------------------------------------------")

    try:
        line1 = sys.stdin.readline().strip()
        if not line1: return
        
        parts = list(map(int, line1.split()))
        P = parts[0]
        D = parts[1]
        
        all_busy_intervals = []
        
        for _ in range(P):
            # Read number of intervals for this person
            num_intervals = int(sys.stdin.readline().strip())
            for _ in range(num_intervals):
                time_line = sys.stdin.readline().strip()
                start_str, end_str = time_line.split()
                all_busy_intervals.append(
                    (time_to_minutes(start_str), time_to_minutes(end_str))
                )
        
        result = scheduler.find_earliest_slot(all_busy_intervals, D)
        print("\nOutput:")
        print(result)

    except ValueError:
        print("Error: Invalid Input Format")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        run_internal_test()
    else:
        print("Select Mode:")
        print("1. Internal Test")
        print("2. User Input (Manual Type/Paste)")
        choice = input("Choice: ").strip()
        
        if choice == '1':
            run_internal_test()
        else:
            run_user_input()