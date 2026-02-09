import streamlit as st, requests, pandas as pd, time, os
st.set_page_config(page_title="Client Dashboard", layout="wide")
st.title("Mental Health Tracker — Client")
api = st.sidebar.text_input("Backend URL", value="http://127.0.0.1:8000")
device_id = st.sidebar.text_input("Device ID", value="")
poll = st.sidebar.checkbox("Auto-poll", value=True)
play = st.sidebar.checkbox("Play alert sound", value=True)
if device_id=="": st.warning("Enter Device ID"); st.stop()
status = st.empty(); col1,col2 = st.columns([1,2])
with col1:
    hr = st.metric("Heart Rate","-"); gsr = st.metric("GSR","-"); hrv = st.metric("HRV","-")
with col2: chart = st.empty()
log_area = st.empty()
if os.path.exists("concept_diagram.png"):
    st.sidebar.image("concept_diagram.png", caption="System Concept Diagram")
while True:
    try:
        r = requests.get(f"{api}/v1/latest/{device_id}", timeout=2)
        if r.status_code==200:
            data = r.json(); label_map={0:"Normal",1:"Anxiety",2:"Panic",3:"Seizure"}
            label = label_map.get(data.get("pred"), "Unknown")
            status.markdown(f"**State:** {label}  •  Conf: {data.get('conf'):.2f}")
            hr.metric("Heart Rate", int(data.get('hr',0))); gsr.metric("GSR", data.get('gsr',0)); hrv.metric("HRV", data.get('hrv',0))
            rh = requests.get(f"{api}/v1/history/{device_id}?n=120", timeout=3); df = pd.DataFrame(rh.json())
            chart.line_chart(df[["hr","gsr","hrv","temp"]].fillna(method='ffill'))
            log_area.table(df.tail(6)[["timestamp","hr","gsr","hrv","pred","conf","pre_attack"]])
            if data.get('pred') in [2,3]:
                st.error("🚨 Attack detected!"); 
                if play and os.path.exists("alert.wav"): st.audio("alert.wav")
            elif data.get('pre_attack'):
                st.warning("⚠️ Pre-attack detected")
        else:
            status.markdown("No data yet")
    except Exception as e:
        status.markdown("Backend unreachable: "+str(e))
    if not poll: break
    time.sleep(2.0)