import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn import svm
from sklearn.metrics import accuracy_score,precision_score,recall_score
import pickle
Diabetes_Data=pd.read_csv("diabetes.csv")
#print(Diabetes_Data.head())
input=Diabetes_Data.drop(columns="Outcome",axis=1)
output=Diabetes_Data["Outcome"]
#print(output.value_counts())
X_train,X_test,y_train,y_test=train_test_split(input,output,test_size=0.2,random_state=42,stratify=output)
#print(input.shape,np.array(X_train).shape,np.array(X_test).shape)
SS=StandardScaler()
scaled_X_trained_input=SS.fit_transform(X_train)
scaled_Xtrained_input=np.round(scaled_X_trained_input,2)
scaled_X_test_input=SS.transform(X_test)
scaled_Xtest_input=np.round(scaled_X_test_input,2)
#np.set_printoptions(precision=2) works same as round
#print(scaled_input)
model =svm.SVC(kernel="rbf", C=0.5, gamma=0.1, class_weight='balanced')
model.fit(scaled_Xtrained_input,y_train)
pickle.dump(model,open("diabetes_disease_model.pkl","wb"))
pickle.dump(SS,open("diabetes_scalar.pkl","wb"))
X_train_predction=model.predict(scaled_Xtrained_input)
X_trained_accuracy_score=accuracy_score(y_train,X_train_predction)
X_trained_precision_score=precision_score(y_train,X_train_predction)
X_trained_recall_score=recall_score(y_train,X_train_predction)
print("The Accuracy Score of the trained data is:",X_trained_accuracy_score)
print("The precision Score of the trained data is:",X_trained_precision_score)
print("The Recall Score of the trained data is:",X_trained_recall_score)
y_train_predction=model.predict(scaled_X_test_input)
y_trained_accuracy_score=accuracy_score(y_test,y_train_predction)
y_trained_precision_score=precision_score(y_test,y_train_predction)
y_trained_recall_score=recall_score(y_test,y_train_predction)
input1=(5,139,64,35,140,28.6,0.411,26)
input_array=np.asarray(input1)
reshape_array=input_array.reshape(1,-1)
scaledinput=SS.transform(reshape_array)
prediction=model.predict(scaledinput)
print(prediction)
