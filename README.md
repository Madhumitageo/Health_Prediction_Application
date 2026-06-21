# Project Title

This project is about Health Prediction Application using patient blood test

# Custom ML model for prediction

 Laboratory data of Age,Glucose,Hemoglobin,Cholestrol containing 12,009 patient details has been used to train and test ML model

# Ranges of inputs
    --Age: 18-90
    --Glucose:70-157
    --Hemoglobin:2-50
    --Cholestrol:200-281

# Types of Health Risk
  Trained ML Model will suggest nine types of health risk
    --Anemia

    --Asthma

    --Cardiovascular disease

    --Diabetics

    --Heart attack

    --Infection

    --Kidney Disease

    --Liver Disease
    
    --Pancreatitis  

# Save trained ML model as .pkl
  trained/custom ML model is saved as random_forest_model.pkl. 

  Accuracy of custom ML model is 0.9.

  label_encoder.pkl is saved for reverse encode of health risk from numerical to string.

# Health Prediction Web Application (HPWA)
  create new environment named as **myenv** with python version 3.11

  Activate myenv : **conda activate myenv**

  Install python libraries : **pip install -r requirements.txt** 

  Run web application : **streamlit run app.py**

# Inputs of HPWA and it's validation
  The application should collect and manage the following information for each contact:

    --Full Name : Can be anything or blank

    --Date of Birth: have to choose from calender and will not be future date

    --Email Address: valid email address format 

    --Glucose:numeric

    --Haemoglobin:numeric

    --Cholesterol:numeric

    --Remarks:Generated from custom ML model

# Results from HPWA
  If all inputs are correct, HPWA predict types of health Risk.

  Health Risk data is saved in health_prediction.db for future use.

  Health Risk data can be downloaded also as csv with button ** Download Full Patient Record ** 

  If ranges of Age, Glucose, Hemoglobin,Cholestrol is out of range mentioned above HPWA will predict **Consult Doctor** and will not be saved in database.

# Limitation of HPWA
  -- More input variables such as RBC, WBC, Spirometry, Creatinine etc. shouild be included in traning data for more accurate prediction.

  -- Data for healthy persons also is needed to include.

  -- HPWA requires testing on larger datasets to evaluate system latency, scalability, and performance under real-world conditions.      
