import asyncio
from bleak import BleakClient
import pyttsx3
import pandas as pd
from datetime import datetime

# --- CONFIGURATION ---
THRESHOLD = 40    # Teen POTS threshold (+40 BPM)
address = "DC:D5:44:A5:18:59"
HR_UUID = "00002a37-0000-1000-8000-00805f9b34fb"

# --- GLOBAL STORAGE ---
baseline_hr = 0
reading_history = []
log_data = {"Time": [], "BPM": [], "Status": []} 

def callback(sender, data):
    global baseline_hr
    
    current_hr = data[1]
    engine = pyttsx3.init() 
    now = datetime.now().strftime("%H:%M:%S")

    # 1. Update history for the Rolling Average
    reading_history.append(current_hr)
    if len(reading_history) > 50:
        reading_history.pop(0)

    # 2. Calculate the average baseline
    baseline_hr = sum(reading_history) / len(reading_history)

    # 3. Triage Logic (Starts after 20 readings)
    if len(reading_history) >= 20:
        diff = current_hr - baseline_hr
        status = "SPIKE" if diff >= THRESHOLD else "Normal"
        
        print(f"BPM: {current_hr} | Avg: {baseline_hr:.1f} | Diff: +{diff:.1f} | {status}")

        if diff >= THRESHOLD:
            print("!!! POTS SPIKE DETECTED !!!")
            engine.say("POTS Spike detected. Please sit down.")
            engine.runAndWait()
            
        # Log data to dictionary
        log_data["Time"].append(now)
        log_data["BPM"].append(current_hr)
        log_data["Status"].append(status)
    else:
        # Initial learning phase
        print(f"Calibrating Baseline... ({len(reading_history)}/20)")
        log_data["Time"].append(now)
        log_data["BPM"].append(current_hr)
        log_data["Status"].append("Learning")

    # 4. Save to CSV every second
    pd.DataFrame(log_data).to_csv("heart_log.csv", index=False)

async def main(address):
    async with BleakClient(address) as client:
        print(f"Connected! Sync-Triage is monitoring your heart rate...")
        await client.start_notify(HR_UUID, callback)
        while True:
            await asyncio.sleep(1)

# Run the app
try:
    asyncio.run(main(address))
except KeyboardInterrupt:
    print("\nMonitoring stopped. Data saved to heart_log.csv.")