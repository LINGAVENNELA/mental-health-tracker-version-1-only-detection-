import numpy as np, pandas as pd, math
def sample_from_range(mean, std, low=None, high=None, integer=False):
    x = np.random.normal(loc=mean, scale=std)
    if integer:
        x = int(round(x))
    if low is not None:
        x = max(x, low)
    if high is not None:
        x = min(x, high)
    return x

def generate_sample(label=None, include_env=True):
    if label is None:
        label = np.random.choice([0,1,2,3], p=[0.6,0.2,0.15,0.05])
    if label==0:
        hr = sample_from_range(75,6,60,100,integer=True); rr=sample_from_range(16,1.5,12,20); gsr=sample_from_range(10,3,5,15); hrv=sample_from_range(70,10,50,100)
    elif label==1:
        hr = sample_from_range(95,8,85,110,integer=True); rr=sample_from_range(19,2,16,22); gsr=sample_from_range(20,5,15,30); hrv=sample_from_range(45,8,30,60)
    elif label==2:
        hr = sample_from_range(150,20,120,200,integer=True); rr=sample_from_range(30,6,25,40); gsr=sample_from_range(35,8,20,60); hrv=sample_from_range(30,8,20,50)
    else:
        hr = sample_from_range(170,25,130,230,integer=True); rr=sample_from_range(12,5,4,40); gsr=sample_from_range(45,12,25,80); hrv=sample_from_range(15,8,5,40)
    temp = sample_from_range(33.5 if label<2 else 30,1,26,39)
    spo2 = sample_from_range(98 if label<3 else 92,1.5,70,100)
    acc = sample_from_range(0.5 if label==0 else 3.0,1.5,0,15)
    light = sample_from_range(300,80,0,1000) if include_env else None
    humidity = sample_from_range(45,8,10,90) if include_env else None
    noise = sample_from_range(35,10,20,100) if include_env else None
    hrv_ln = float(np.log(max(hrv,1)))
    gsr_norm = float(gsr/(1+0.01*gsr))
    stress_index = float((hr/100.0)*(1/(hrv/50.0))*(gsr/20.0))
    return {"hr":int(hr),"rr":float(rr),"gsr":round(float(gsr),2),"hrv":round(float(hrv),2),
            "temp":round(float(temp),2),"spo2":round(float(spo2),2),"acc":round(float(acc),2),
            "hrv_ln":hrv_ln,"gsr_norm":gsr_norm,"stress_index":stress_index,
            "light": None if light is None else round(float(light),1),
            "humidity": None if humidity is None else round(float(humidity),1),
            "noise": None if noise is None else round(float(noise),1)}

def generate_dataset(n_per_class=200, include_env=True, seed=42):
    np.random.seed(seed)
    rows=[]
    for lab in [0,1,2,3]:
        for _ in range(n_per_class):
            s = generate_sample(lab, include_env)
            s['label']=lab
            rows.append(s)
    df = pd.DataFrame(rows)
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)

def detect_pre_attack(window_df):
    if window_df.shape[0] < 4: return False
    s_trend = window_df['stress_index'].iloc[-1] - window_df['stress_index'].iloc[0]
    hrv_trend = window_df['hrv'].iloc[-1] - window_df['hrv'].iloc[0]
    hr_trend = window_df['hr'].iloc[-1] - window_df['hr'].iloc[0]
    return (s_trend>0.25 and hrv_trend < -4 and hr_trend > 8)

class FalsePositiveFilter:
    def __init__(self, window=5, min_consistent=2):
        self.window = window
        self.min_consistent = min_consistent
        self.buffer = []
    def add(self, pred):
        self.buffer.append(pred)
        if len(self.buffer) > self.window:
            self.buffer.pop(0)
        attacks = sum(1 for p in self.buffer if p in [2,3])
        return attacks >= self.min_consistent
