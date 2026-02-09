import streamlit as st, requests, pandas as pd, joblib, time, os
st.set_page_config(page_title="Research Dashboard", layout="wide")
st.title("Developer / Research Dashboard")
api = st.sidebar.text_input("Backend URL", value="http://127.0.0.1:8000")
device_id = st.sidebar.text_input("Device ID", value="")
if device_id=="": st.warning("Enter Device ID"); st.stop()
st.sidebar.image("concept_diagram.png") if os.path.exists("concept_diagram.png") else st.sidebar.write("Concept diagram available after generation.")
if st.button("Explain last sample (SHAP)"):
    try:
        import shap, numpy as np
        st.info("Computing SHAP (may take time)...")
        r = requests.get(f"{api}/v1/history/{device_id}?n=120", timeout=5)
        df = pd.DataFrame(r.json())
        X = df.drop(columns=[c for c in ['timestamp','device_id','pred','conf','pre_attack'] if c in df.columns], errors='ignore').astype(float).fillna(0)
        model = joblib.load("model.pkl")
        background = X.sample(min(50, len(X)), random_state=1)
        expl = shap.KernelExplainer(lambda x: model.predict_proba(x), background)
        vals = expl.shap_values(X.tail(1))
        pred = int(df.tail(1)['pred'].values[0]); sv = vals[pred][0]
        features = X.columns.tolist(); contrib = sorted(zip(features, sv), key=lambda x: -abs(x[1]))[:8]
        st.table(pandas.DataFrame(contrib, columns=["feature","shap_value"]))
    except Exception as e:
        st.error("SHAP failed: "+str(e))
# live history chart
try:
    r = requests.get(f"{api}/v1/history/{device_id}?n=200", timeout=3); df = pd.DataFrame(r.json())
    st.line_chart(df[["hr","gsr","hrv","temp"]].fillna(method='ffill'))
    st.table(df.tail(8)[["timestamp","hr","gsr","hrv","pred","conf","pre_attack"]])
except Exception as e:
    st.write("No data yet: "+str(e))