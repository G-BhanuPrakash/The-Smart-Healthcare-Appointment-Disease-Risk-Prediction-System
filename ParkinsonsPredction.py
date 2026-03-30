import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn import svm
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import pickle
# Load dataset
df = pd.read_csv("parkinson_dataset.csv")
X = df.drop(columns=['name', 'status'])
y = df['status']
# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
# Feature scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
# SVM model
model = svm.SVC(
    kernel='rbf',
    C=1.5,
    gamma='scale',
    class_weight='balanced',
    probability=True,
    random_state=42
)
# Cross-validation
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
X_scaled_full = scaler.fit_transform(X)  # scaling full data for CV
cv_recall = cross_val_score(model, X_scaled_full, y, cv=cv, scoring='recall')
print("Cross-Validation Recall Scores:", cv_recall)
print("Mean CV Recall:", cv_recall.mean())

# Train model
model.fit(X_train_scaled, y_train)

# Save model & scaler
pickle.dump(model, open("parkinsons_disease_model.pkl", "wb"))
pickle.dump(scaler, open("parkinsons_scaler.pkl", "wb"))

# Predictions
train_pred = model.predict(X_train_scaled)
test_pred = model.predict(X_test_scaled)

# Metrics
print("\nFINAL TRAIN METRICS")
print("Accuracy:", accuracy_score(y_train, train_pred))
print("Precision:", precision_score(y_train, train_pred))
print("Recall:", recall_score(y_train, train_pred))
print("F1-score:", f1_score(y_train, train_pred))

print("\nFINAL TEST METRICS")
print("Accuracy:", accuracy_score(y_test, test_pred))
print("Precision:", precision_score(y_test, test_pred))
print("Recall:", recall_score(y_test, test_pred))
print("F1-score:", f1_score(y_test, test_pred))
