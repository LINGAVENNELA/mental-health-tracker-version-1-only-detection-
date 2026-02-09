from svm_utils import generate_dataset
import joblib, json
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.calibration import CalibratedClassifierCV
from imblearn.over_sampling import SMOTE
print("Preparing synthetic dataset...")
df = generate_dataset(n_per_class=220, include_env=True)
X = df.drop(columns=["label"]); y = df["label"]
X_train, X_test, y_train, y_test = train_test_split(X,y,stratify=y,test_size=0.2,random_state=42)
print("Resampling with SMOTE...")
sm = SMOTE(random_state=42); X_res, y_res = sm.fit_resample(X_train, y_train)
print("Training SVM (this runs quickly)...")
pipeline = Pipeline([("scaler",StandardScaler()),("svc",SVC(kernel='rbf',probability=True,random_state=42,C=1.0,gamma='scale'))])
pipeline.fit(X_res, y_res)
clf = CalibratedClassifierCV(pipeline, cv='prefit', method='sigmoid')
clf.fit(X_res, y_res)
preds = clf.predict(X_test)
acc = accuracy_score(y_test, preds)
print("Test accuracy (synthetic):", acc)
print(classification_report(y_test, preds))
joblib.dump(clf, "model.pkl")
with open("model_report.json","w") as f:
    json.dump({"accuracy": float(acc)}, f)
print("Saved model.pkl and model_report.json")