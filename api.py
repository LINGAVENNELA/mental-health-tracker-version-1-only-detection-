from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import joblib, os, json, asyncio, time
from collections import deque
import numpy as np, pandas as pd
from svm_utils import detect_pre_attack, FalsePositiveFilter
import uvicorn
app = FastAPI(title="MentalHealth API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
MODEL_PATH = "model.pkl"
model = None
if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)
store = {}
LOG_FOLDER = "logs"; os.makedirs(LOG_FOLDER, exist_ok=True)
class WSManager:
    def __init__(self):
        self.conns = {}
    async def connect(self, websocket: WebSocket, device_id:str):
        await websocket.accept(); self.conns.setdefault(device_id, []).append(websocket)
    def disconnect(self, websocket, device_id):
        if device_id in self.conns and websocket in self.conns[device_id]:
            self.conns[device_id].remove(websocket)
    async def broadcast(self, device_id, message):
        conns = list(self.conns.get(device_id, []))
        for c in conns:
            try:
                await c.send_json(message)
            except:
                pass
wsmanager = WSManager()

@app.post("/v1/device/{device_id}/data")
async def receive(device_id: str, payload: dict):
    global model, store
    data = payload.copy()
    try:
        hrv = float(data.get("hrv",0)); hr=float(data.get("hr",0)); gsr=float(data.get("gsr",0))
        data["hrv_ln"] = float(np.log(max(hrv,1))); data["gsr_norm"]=float(gsr/(1+0.01*gsr))
        data["stress_index"]=float((hr/100.0)*(1/(hrv/50.0))*(gsr/20.0))
    except:
        pass
    features = ["hr","rr","gsr","hrv","temp","spo2","acc","hrv_ln","gsr_norm","stress_index","light","humidity","noise"]
    X = np.array([[float(data.get(f,0) if data.get(f,0) is not None else 0) for f in features]])
    if model is not None:
        pred = int(model.predict(X)[0]); conf = float(np.max(model.predict_proba(X)[0]))
    else:
        pred = None; conf = 0.0
    data["pred"]=pred; data["conf"]=conf; data["timestamp"]=data.get("timestamp", time.strftime("%Y-%m-%d %H:%M:%S"))
    if device_id not in store:
        store[device_id] = {"history": deque(maxlen=5000), "alerts": [], "filt": FalsePositiveFilter()}
    store[device_id]["history"].append(data)
    pre=False
    try:
        df = pd.DataFrame(list(store[device_id]["history"])).tail(6).astype(float)
        pre = detect_pre_attack(df)
    except:
        pre=False
    data["pre_attack"]=pre
    fpf = store[device_id]["filt"]
    is_attack = pred in [2,3] and fpf.add(pred)
    if is_attack:
        store[device_id]["alerts"].append({"timestamp":data["timestamp"], "pred":pred, "conf":conf})
    csvfile = os.path.join(LOG_FOLDER, f"session_{device_id}.csv")
    write_header = not os.path.exists(csvfile)
    with open(csvfile,"a",newline='') as cf:
        from csv import writer
        w=writer(cf)
        if write_header:
            w.writerow(list(data.keys()))
        w.writerow([data.get(k,"") for k in data.keys()])
    await wsmanager.broadcast(device_id, data)
    return {"status":"ok","pred":pred,"conf":conf,"pre_attack":pre,"is_attack":bool(is_attack)}

@app.get("/v1/latest/{device_id}")
async def latest(device_id: str):
    if device_id not in store or len(store[device_id]["history"])==0:
        return {"error":"no data"}
    return list(store[device_id]["history"])[-1]

@app.get("/v1/history/{device_id}")
async def history(device_id: str, n:int=100):
    if device_id not in store:
        return {"error":"no data"}
    return list(store[device_id]["history"])[-n:]

@app.websocket("/ws/{device_id}")
async def websocket_endpoint(websocket: WebSocket, device_id: str):
    await wsmanager.connect(websocket, device_id)
    try:
        while True:
            await websocket.receive_text()
    except Exception as e:
        wsmanager.disconnect(websocket, device_id)

if __name__ == '__main__':
    uvicorn.run("api:app", host="0.0.0.0", port=8000)