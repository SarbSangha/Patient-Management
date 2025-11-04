import streamlit as st
import requests
import pandas as pd
from pydantic import BaseModel, Field, computed_field
from typing import Annotated,Literal

# --- Configuration ---
# This is the URL where your FastAPI app is running
API_URL = "http://127.0.0.1:8000"

# --- Pydantic Model (for reference in Streamlit, optional but good practice) ---
# This helps Streamlit's st.form, but the *real* validation
# still happens in the FastAPI backend.
class Patient(BaseModel):
    id: str
    name: str
    city: str
    age: int
    gender: Literal['male', 'female']
    height: float
    weight: float

# --- Streamlit UI ---

st.set_page_config(layout="wide")
st.title("🏥 Patient Data Management")

# --- Section 1: View All Patients ---
st.header("View All Patients")

if st.button("Load All Patient Data"):
    try:
        # This is the "integration" part:
        # The Streamlit app sends a GET request to the FastAPI app.
        response = requests.get(f"{API_URL}/view")
        
        if response.status_code == 200:
            data = response.json()
            
            # Use Pandas to display the data nicely
            # `orient='index'` makes the Patient IDs the row labels
            df = pd.DataFrame.from_dict(data, orient='index')
            st.dataframe(df)
        else:
            st.error(f"Error loading data: {response.json().get('detail')}")
    except requests.exceptions.ConnectionError:
        st.error("Failed to connect to the FastAPI server. Is it running?")

# --- Section 2: Create a New Patient ---
st.header("Create New Patient")

# `st.form` groups inputs and waits for the "Submit" button
with st.form(key="create_patient_form"):
    st.subheader("Enter Patient Details:")
    
    # Create input fields for each patient attribute
    p_id = st.text_input("Patient ID (e.g., P005)")
    p_name = st.text_input("Name")
    p_city = st.text_input("City")
    p_age = st.number_input("Age", min_value=0, max_value=120, step=1)
    p_gender = st.selectbox("Gender", ["male", "female"])
    p_height = st.number_input("Height (in meters, e.g., 1.75)", min_value=0.1, format="%.2f")
    p_weight = st.number_input("Weight (in kg, e.g., 70.5)", min_value=0.1, format="%.2f")

    # The submit button for the form
    submitted = st.form_submit_button("Create Patient")

if submitted:
    # When the user clicks "Create Patient":
    # 1. We build the data payload (a simple dictionary)
    patient_data = {
        "id": p_id,
        "name": p_name,
        "city": p_city,
        "age": p_age,
        "gender": p_gender,
        "height": p_height,
        "weight": p_weight
    }
    
    try:
        # 2. We send this data in a POST request to the FastAPI /create endpoint
        response = requests.post(f"{API_URL}/create", json=patient_data)
        
        if response.status_code == 201:  # 201 Created
            st.success("Patient created successfully!")
            st.json(response.json())
        else:
            # Show the validation error from FastAPI (e.g., "Patient ID already exists")
            st.error(f"Error: {response.json().get('detail')}")
            
    except requests.exceptions.ConnectionError:
        st.error("Failed to connect to the FastAPI server. Is it running?")
