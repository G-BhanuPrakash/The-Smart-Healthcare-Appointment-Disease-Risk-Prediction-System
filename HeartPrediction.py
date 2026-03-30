import numpy as np
import pandas as pd 
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,precision_score,recall_score
import pickle
heart_data=pd.read_csv("C:/Users/Administrator/Desktop/python/models/heart_disease_data.csv")
"""print(heart_data.head())
print(heart_data.shape)
print(heart_data.isnull().sum())"""
input=heart_data.drop(columns="target",axis=1)
output=heart_data["target"]
X_train,X_test,y_train,y_test=train_test_split(input,output,random_state=42,stratify=output,test_size=0.2)
"""print(input.shape)
print(np.array(X_train).shape)
print(np.array(X_test).shape)
print(output.value_counts())#data is not imbalanced"""
model=LogisticRegression(max_iter=1000)
#training the data using traning data
model.fit(X_train,y_train)
pickle.dump(model, open("heart_disease_model.pkl", "wb"))
X_train_prediction=model.predict(X_train)
trained_data_accuracy=accuracy_score(y_train,X_train_prediction)
trained_data_precision=precision_score(y_train,X_train_prediction)
trained_data_recall=recall_score(y_train,X_train_prediction)
print(f"The Accuracy Score of the trained data is: {trained_data_accuracy}")
print(f"The precision Score of the trained data is: {trained_data_precision}")
print(f"The Recall Score of the trained data is: {trained_data_recall}")
#training the data using test data
X_test_predction=model.predict(X_test)
test_data_accuracy=accuracy_score(y_test,X_test_predction)
test_data_precision=precision_score(y_test,X_test_predction)
test_data_recall=recall_score(y_test,X_test_predction)
print(f"The Accuracy Score of the test data is: {test_data_accuracy}")
print(f"The precision Score of the test data is: {test_data_precision}")
print(f"The Recall Score of the test data is: {test_data_recall}")
#here the accuracy score of trained and tested data has no huge difference.i can say that moodel is not overfitted
input1=model.predict(pd.DataFrame([[63,1,3,145,233,1,0,150,0,2.3,0,0,1]],columns=input.columns))
if (input1[0]==1):
    print("for the input values the person is having heart disease")
else:
    print("for the input values the person is not having heart disease")

 
