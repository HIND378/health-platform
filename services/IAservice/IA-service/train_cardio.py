import os
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score
import joblib

# Le CSV est dans services/data/ ; le .pkl produit doit aller dans services/
# (là où predict.py le charge).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SERVICES_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
df = pd.read_csv(os.path.join(SERVICES_DIR, "data", "heart.csv"))

X = df.drop('target', axis=1)
y = df['target']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = Pipeline([
    ('scaler', StandardScaler()),
    ('clf', GradientBoostingClassifier(n_estimators=150, random_state=42))
])

model.fit(X_train, y_train)
acc = accuracy_score(y_test, model.predict(X_test))
print(f"Accuracy cardio: {acc:.2%}")

model_path = os.path.join(SERVICES_DIR, "cardio_model.pkl")
joblib.dump(model, model_path)
print(f"Fichier cree : {model_path}")
model2 = joblib.load(model_path)
print(model2)
