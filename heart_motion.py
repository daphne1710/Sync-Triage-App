import asyncio
from bleak import BleakClient
import pyttsx3
import pandas as pd
from datetime import datetime

# 1. SETUP THE LOGBOOK SLOTS
HR_UUID = "00002a37-0000-1000-8000-00805f9b34fb"
CALIBRATION_LIMIT = 20
baseline_hr = None
reading_history = []
log_data = {"Time": [], "BPM": [], "Status": []} 

def callback(sender, data):
    global baseline_hr
    current_hr = data[1]
    engine = pyttsx3.init() 
    
    # 2. GET THE TIME FOR THE LOG
    now = datetime.now().strftime("%H:%M:%S")

    if baseline_hr is None:
        reading_history.append(current_hr)
        print(f"Calibrating... ({len(reading_history)}/{CALIBRATION_LIMIT})")
        
        # Log the calibration data
        log_data["Time"].append(now)
        log_data["BPM"].append(current_hr)
        log_data["Status"].append("Calibrating")

        if len(reading_history) >= CALIBRATION_LIMIT:
            baseline_hr = sum(reading_history) / len(reading_history)
            print(f"--- Baseline: {baseline_hr:.1f} BPM ---")
            engine.say("Calibration complete.")
            engine.runAndWait()
    else:
        diff = current_hr - baseline_hr
        status = "SPIKE" if diff >= 30 else "Normal"
        print(f"BPM: {current_hr} | Change: +{diff:.1f}")
        
        # Log the monitoring data
        log_data["Time"].append(now)
        log_data["BPM"].append(current_hr)
        log_data["Status"].append(status)

        if diff >= 30:
            print("!!! SPIKE !!!")
            engine.say("Please sit down.")
            engine.runAndWait()

    # 3. ACTUALLY SAVE THE FILE (This was the missing piece!)
    pd.DataFrame(log_data).to_csv("heart_log.csv", index=False)

async def main(address):
    async with BleakClient(address) as client:
        print("Connected! Monitoring...")
        await client.start_notify(HR_UUID, callback)
        while True:
            await asyncio.sleep(1)

address = "DC:D5:44:A5:18:59"
asyncio.run(main(address))