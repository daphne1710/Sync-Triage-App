import streamlit as st
import numpy as np
import random
from streamlit_autorefresh import st_autorefresh

# -----------------------------
# AUTO REFRESH (MUST BE FIRST)
# -----------------------------
st_autorefresh(interval=1000, key="loop")

st.title("🫀 POTS Digital Twin Simulator (Fixed Time Physics)")

# -----------------------------
# INIT STATE
# -----------------------------
if "hr" not in st.session_state:
    st.session_state.hr = 70.0
    st.session_state.blood_pooling = 0.0
    st.session_state.stress = 0.2
    st.session_state.spike_time = 0
    st.session_state.prev_posture = "Sitting"
    st.session_state.tick = 0
    st.session_state.stand_event = 0

# -----------------------------
# CONTROLS
# -----------------------------
posture = st.selectbox("Posture", ["Sitting", "Standing", "Walking"])
movement = st.slider("Movement Intensity", 0.0, 2.0, 0.1)

stand_trigger = st.button("⬆️ Simulate Stand-Up Event")

# -----------------------------
# TICK SYSTEM (TIME BASED ENGINE)
# -----------------------------
st.session_state.tick += 1

# -----------------------------
# STANDING EVENT (PERSISTENT)
# -----------------------------
if stand_trigger:
    st.session_state.stand_event = 5  # lasts 5 seconds

if st.session_state.stand_event > 0:
    st.session_state.stand_event -= 1
    is_standing_event = True
else:
    is_standing_event = False

# -----------------------------
# 1. POSTURE EFFECT (POOLING LOGIC)
# -----------------------------
if is_standing_event:
    st.session_state.blood_pooling += 0.12  # gradual pooling (not instant spike)

# natural decay (venous return recovery)
st.session_state.blood_pooling *= 0.985

# -----------------------------
# 2. POSTURE LOAD
# -----------------------------
if posture == "Sitting":
    posture_load = 0.0
elif posture == "Standing":
    posture_load = 1.0
else:
    posture_load = 1.2

# -----------------------------
# 3. AUTONOMIC STRESS MODEL
# -----------------------------
st.session_state.stress += st.session_state.blood_pooling * 0.04
st.session_state.stress *= 0.99  # recovery

stress = np.clip(st.session_state.stress, 0, 1)

# -----------------------------
# 4. PHYSIOLOGICAL DEMAND MODEL
# -----------------------------
movement_load = movement * 15
pooling_effect = st.session_state.blood_pooling * 40
posture_effect = posture_load * 18

target_hr = 70 + movement_load + pooling_effect + posture_effect

# -----------------------------
# 5. CARDIOVASCULAR INERTIA (KEY FIX)
# -----------------------------
hr = st.session_state.hr
hr += (target_hr - hr) * 0.09  # lagged response (real physiology)

# biological noise
hr += random.uniform(-0.6, 0.6)

st.session_state.hr = hr
st.session_state.prev_posture = posture

# -----------------------------
# 6. HRV PROXY
# -----------------------------
hrv = max(15, 85 - (stress * 60) - (st.session_state.blood_pooling * 45))

# -----------------------------
# 7. CORE POTS MODEL
# -----------------------------
hr_delta = hr - 70

autonomic_mismatch = hr_delta - (movement_load * 0.6)

pots_score = (
    autonomic_mismatch +
    (st.session_state.blood_pooling * 25) +
    (stress * 15)
)

# -----------------------------
# 8. SYNCOPE RISK
# -----------------------------
syncope_risk = (
    st.session_state.blood_pooling * 45 +
    stress * 35
)

# -----------------------------
# 9. SPIKE TIMER (SUSTAINED STATE)
# -----------------------------
if pots_score > 25 and posture in ["Standing", "Walking"]:
    st.session_state.spike_time += 1
else:
    st.session_state.spike_time = max(0, st.session_state.spike_time - 1)

# -----------------------------
# OUTPUTS
# -----------------------------
st.metric("Heart Rate", f"{hr:.1f} BPM", f"{hr_delta:+.1f}")
st.metric("HRV (proxy)", f"{hrv:.1f} ms")
st.metric("Blood Pooling", f"{st.session_state.blood_pooling:.3f}")
st.metric("Autonomic Stress", f"{stress:.2f}")
st.metric("POTS Score", f"{pots_score:.1f}")
st.metric("Syncope Risk", f"{syncope_risk:.1f}%")
st.metric("Spike Duration", f"{st.session_state.spike_time}s")

# -----------------------------
# CLASSIFICATION
# -----------------------------
if syncope_risk > 60:
    st.error("🆘 HIGH FAINTING RISK (Syncope Zone)")

elif st.session_state.spike_time > 10:
    st.error("⚠️ SUSTAINED AUTONOMIC TACHYCARDIA")

elif pots_score > 25:
    st.warning("⚠️ POTS-LIKE RESPONSE DETECTED")

else:
    st.success("Stable physiology")

# -----------------------------
# DEBUG (THIS CONFIRMS IT IS WORKING)
# -----------------------------
st.write("### Debug State")

st.write({
    "tick": st.session_state.tick,
    "HR": round(hr, 2),
    "Pooling": round(st.session_state.blood_pooling, 3),
    "Stress": round(stress, 3),
    "Spike Time": st.session_state.spike_time,
    "Stand Event Active": is_standing_event
})

# -----------------------------
# EXPLANATION
# -----------------------------
st.write("### Mechanism Summary")
st.write("""
- Standing causes delayed blood pooling  
- HR responds with physiological lag  
- Stress accumulates over time  
- POTS emerges from sustained mismatch  
""")