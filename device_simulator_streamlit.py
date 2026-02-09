import streamlit as st, requests, time, uuid
from svm_utils import generate_sample
from datetime import datetime
st.set_page_config(page_title="Device Simulator", layout="centered")
st.title("Wrist Wearable Simulator (Streamlit)")
api_url = st.text_input("Backend URL", value="http://127.0.0.1:8000")
device_id = st.text_input("Device ID", value=str(uuid.uuid4())[:8])
col1, col2 = st.columns([2,1])
with col1:
    start = st.button("Start Device")
    stop = st.button("Stop Device")
    label_override = st.selectbox("Force label", options=["Auto","Normal","Anxiety","Panic","Seizure"])
    noise = st.slider("Sensor noise", 0.0, 1.0, 0.2)
with col2:
    battery = st.progress(100)
    latency = st.slider("Simulated latency (s)", 0.0, 2.0, 0.2)
    st.markdown("**Conceptual flow**")
    st.image("concept_diagram.png", use_column_width=True) if os.path.exists("concept_diagram.png") else st.write("Concept diagram will appear in developer dashboard.")
if 'running' not in st.session_state: st.session_state.running=False
if 'battery' not in st.session_state: st.session_state.battery=100.0
if start: st.session_state.running=True
if stop: st.session_state.running=False

def post_sample(sample):
    try:
        r = requests.post(f"{api_url}/v1/device/{device_id}/data", json=sample, timeout=3)
        return r.json()
    except Exception as e:
        return {"error":str(e)}

if st.session_state.running:
    sample = generate_sample() if label_override=="Auto" else generate_sample()
    sample["device_id"]=device_id; sample["timestamp"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # include env sensors
    env = generate_sample(label=None, include_env=True)
    sample.update({"light": env["light"], "humidity": env["humidity"], "noise": env["noise"]})
    resp = post_sample(sample)
    st.session_state.battery = max(0.0, st.session_state.battery - (0.25 + 0.001*sample["acc"]))
    battery.progress(st.session_state.battery)
    st.write("Last POST response:", resp)
    time.sleep(2.0 + latency)
else:
    st.info("Press Start to stream data to backend.")