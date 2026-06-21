import streamlit as st
import numpy as np
import pandas as pd
import joblib
import re
from datetime import date
from datetime import datetime
import sqlite3

# Load model and encoder
model = joblib.load('random_forest_model.pkl')
label_encoder = joblib.load('label_encoder.pkl')

#-------------------------------------------------------------------
#Create the Database Connection
#-------------------------------------------------------------------
# SQLite Database

conn = sqlite3.connect(
    'health_prediction.db',
    check_same_thread=False
)

cursor = conn.cursor()

# Create table if not exists

cursor.execute('''
CREATE TABLE IF NOT EXISTS patient_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT,
    email TEXT,
    dob TEXT,
    age INTEGER,
    glucose REAL,
    hemoglobin REAL,
    cholesterol REAL,
    predicted_disease TEXT,
    prediction_time TEXT
)
''')

conn.commit()

#-----------------------------------------------
#Function to save records 
#-----------------------------------------------
def save_patient_record(
    patient_name,
    email,
    dob,
    age,
    glucose,
    hemoglobin,
    cholesterol,
    disease
):

    cursor.execute(
        '''
        INSERT INTO patient_records
        (
            patient_name,
            email,
            dob,
            age,
            glucose,
            hemoglobin,
            cholesterol,
            predicted_disease,
            prediction_time
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            patient_name,
            email,
            str(dob),
            age,
            glucose,
            hemoglobin,
            cholesterol,
            disease,
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )
    )

    conn.commit()

#--------------------------------------------------------------------------

# Load scaler if available
try:
    scaler = joblib.load('scaler.pkl')
    scaler_available = True
except:
    scaler_available = False

st.set_page_config(
    page_title="Health Risk Prediction",
    page_icon="🏥"
)

st.title("🏥 Health Risk Suggestion System")

st.write("Please enter patient details and blood test values.")

# --------------------------------------------------
# Patient Information
# --------------------------------------------------

patient_name = st.text_input("Patient Name")

email = st.text_input("Email Address")

dob = st.date_input(
    "Date of Birth",
    min_value=date(1900, 1, 1),
    max_value=date.today()
)

# Calculate age
today = date.today()

age = (
    today.year
    - dob.year
    - ((today.month, today.day) < (dob.month, dob.day))
)

st.info(f"Calculated Age: {age} years")

# --------------------------------------------------
# Blood Parameters
# --------------------------------------------------

glucose = st.text_input("Glucose")

hemoglobin = st.text_input("Hemoglobin")

cholesterol = st.text_input("Cholesterol")

# --------------------------------------------------
# Prediction Button
# --------------------------------------------------

if st.button(" Health Risk Remark "):

    validation_errors = []

    # ------------------------------------------
    # Email Validation
    # ------------------------------------------

    email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

    if not re.match(email_pattern, email):
        validation_errors.append(
            "Please enter a valid email address."
        )

    # ------------------------------------------
    # DOB Validation
    # ------------------------------------------

    if dob > today:
        validation_errors.append(
            "Date of Birth cannot be a future date."
        )

    # ------------------------------------------
    # Numeric Validation
    # ------------------------------------------

    try:
        glucose = float(glucose)
    except ValueError:
        validation_errors.append(
            "Glucose must be numeric."
        )

    try:
        hemoglobin = float(hemoglobin)
    except ValueError:
        validation_errors.append(
            "Hemoglobin must be numeric."
        )

    try:
        cholesterol = float(cholesterol)
    except ValueError:
        validation_errors.append(
            "Cholesterol must be numeric."
        )

    # ------------------------------------------
    # Stop if validation fails
    # ------------------------------------------

    if validation_errors:

        st.error("Please correct the following errors:")

        for error in validation_errors:
            st.warning(error)

    else:

        # --------------------------------------
        # Medical Range Validation
        # --------------------------------------

        range_errors = []

        if not (18 <= age <= 90):
            range_errors.append(
                "Age should be between 18 and 90 years."
            )

        if not (70 <= glucose <= 157):
            range_errors.append(
                "Glucose should be between 70 and 157."
            )

        if not (2 <= hemoglobin <= 50):
            range_errors.append(
                "Hemoglobin should be between 2 and 50."
            )

        if not (200 <= cholesterol <= 281):
            range_errors.append(
                "Cholesterol should be between 200 and 281."
            )

        if range_errors:

            st.error("⚠ Consult Doctor")

            for error in range_errors:
                st.warning(error)

        else:

            # ----------------------------------
            # Prediction
            # ----------------------------------

            input_data = pd.DataFrame(
                [[age, glucose, hemoglobin, cholesterol]],
                columns=model.feature_names_in_
            )

            if scaler_available:
                input_data = scaler.transform(
                    input_data
                )

            prediction = model.predict(
                input_data
            )

            disease = label_encoder.inverse_transform(
                prediction
            )

            save_patient_record(
                patient_name,
                email,
                dob,
                age,
                glucose,
                hemoglobin,
                cholesterol,
                disease[0]
            )

            st.success(
                f"Health Risk Remark: {disease[0]}"
            )

            st.write("---")
            st.write("### Patient Summary")
            st.write(f"**Name:** {patient_name}")
            st.write(f"**Email:** {email}")
            st.write(f"**Age:** {age}")
            st.write(f"**Disease Prediction:** {disease[0]}")

#-------------------------------------------
''' Display Stored Record'''
#-------------------------------------------

st.write("---")
st.subheader("Patient History")

records = cursor.execute(
    '''
    SELECT
        id,
        patient_name,
        email,
        age,
        predicted_disease,
        prediction_time
    FROM patient_records
    ORDER BY id ASC
    '''
).fetchall()

if records:

    import pandas as pd

    history_df = pd.DataFrame(
        records,
        columns=[
            "Record ID",
            "Name",
            "Email",
            "Age",
            "Predicted Disease",
            "Prediction Time"
        ]
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

#-----------------------------------------------
# Update Operation
#-------------------------------------------------
st.write("---")
st.subheader("Update Patient Record")

record_ids = cursor.execute(
    "SELECT id FROM patient_records"
).fetchall()

record_ids = [r[0] for r in record_ids]

if record_ids:

    update_id = st.selectbox(
        "Select Record ID to Update",
        record_ids
    )

    selected_record = cursor.execute(
        """
        SELECT patient_name,email,glucose,
               hemoglobin,cholesterol
        FROM patient_records
        WHERE id=?
        """,
        (update_id,)
    ).fetchone()

    new_name = st.text_input(
        "Patient Name",
        value=selected_record[0],
        key="update_name"
    )

    new_email = st.text_input(
        "Email",
        value=selected_record[1],
        key="update_email"
    )

    new_glucose = st.number_input(
        "Glucose",
        value=float(selected_record[2])
    )

    new_hemoglobin = st.number_input(
        "Hemoglobin",
        value=float(selected_record[3])
    )

    new_cholesterol = st.number_input(
        "Cholesterol",
        value=float(selected_record[4])
    )

    if st.button("Update Record"):

        cursor.execute(
            """
            UPDATE patient_records
            SET patient_name=?,
                email=?,
                glucose=?,
                hemoglobin=?,
                cholesterol=?
            WHERE id=?
            """,
            (
                new_name,
                new_email,
                new_glucose,
                new_hemoglobin,
                new_cholesterol,
                update_id
            )
        )

        conn.commit()

        st.success("Record Updated Successfully")


#----------------------------------------------------
#Delete Operation
#----------------------------------------------------
st.write("---")
st.subheader("Delete Patient Record")

delete_ids = cursor.execute(
    "SELECT id FROM patient_records"
).fetchall()

delete_ids = [r[0] for r in delete_ids]

if delete_ids:

    delete_id = st.selectbox(
        "Select Record ID to Delete",
        delete_ids,
        key="delete_box"
    )

    if st.button("Delete Record"):

        cursor.execute(
            "DELETE FROM patient_records WHERE id=?",
            (delete_id,)
        )

        conn.commit()

        st.success(
            f"Record {delete_id} deleted successfully."
        )


# # #--------------------------------------------
# # ''' Download record as csv'''
# # #---------------------------------------------

# import pandas as pd

# full_data = pd.read_sql_query(
#     "SELECT * FROM patient_records",
#     conn
# )

# csv = full_data.to_csv(index=False)

# st.download_button(
#     "Download Full Patient Records",
#     csv,
#     "patient_records.csv",
#     "text/csv"
# )