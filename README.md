mental_health_device_v5 — integrated package (single-folder)

Contents:
- api.py                    FastAPI backend (WebSocket + HTTP endpoints)
- device_simulator_streamlit.py   Streamlit simulator with Start/Stop and env sensors
- hardware_circuit_sim.py   Pygame Arduino-style circuit simulator
- app_client.py             Streamlit client dashboard (user view)
- app_research.py           Streamlit research dashboard (SHAP)
- train_model.py            Training script (produces model.pkl)
- model.pkl                 Trained model (produced during packaging)
- svm_utils.py              Data generation & helper functions
- concept_diagram.png       Conceptual diagram (generated if Pillow available)
- run_all.py                Launch helper
- requirements.txt          Dependencies
- alert.wav                 Alert sound
- logs/                     CSV session logs

Quickstart:
1) Create and activate venv:
   python -m venv venv
   # Windows: venv\\Scripts\\activate
   # mac/linux: source venv/bin/activate
2) Install dependencies:
   pip install -r requirements.txt
3) Start API:
   python api.py
4) In another terminal start simulator:
   streamlit run device_simulator_streamlit.py
   copy Device ID into dashboards
5) Start Pygame hardware simulator (optional):
   python hardware_circuit_sim.py
6) Start client dashboard:
   streamlit run app_client.py

Notes:
- Model trained on synthetic data included for demo. Collect real labeled data to reach production accuracy.
- If PIL/Pillow is not installed, concept_diagram.png may be a placeholder.
