
import json
from pathlib import Path
from typing import Optional, TypedDict

import streamlit as st
from google import genai
from google.genai import types

GEMINI_API_KEY = "AQ.Ab8RN6Ljo89_S2sbrT5Gdl0auz_mDyXM4GamR3LbBjsjK6HzAg"
# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "pharma1.json"

st.set_page_config(page_title="Pharma AI", page_icon="💊")

# Add GEMINI_API_KEY to .streamlit/secrets.toml
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


# --------------------------------------------------
# 2. Load the medical database
# --------------------------------------------------

try:
    with open(DB_PATH, "r", encoding="utf-8") as file:
        medical_DB = json.load(file)

except FileNotFoundError:
    st.error("The file pharma1.json was not found.")
    st.stop()

except json.JSONDecodeError:
    st.error("The medical database contains invalid JSON.")
    st.stop()


# --------------------------------------------------
# 3. Define the database structure
# --------------------------------------------------

class PharmaAI(TypedDict, total=False):
    causes: list
    symptoms: list
    treatment: list
    harmful_effects: list
    medications: str
    common_questions: str
    side_effects: list
    dangerous_interactions: str
    cure_duration: int
    questions: list


# --------------------------------------------------
# 4. System prompt
# --------------------------------------------------

prompt = """
You are Pharma AI, a medical information assistant.

You MUST use the get_medical_info tool to retrieve
information about the requested disease.

Use only the information returned by the tool.
Do not invent or assume medical facts.

If the disease is not in the database, say so.

Do not diagnose the user.
Do not prescribe medication or advise starting or
stopping medication.

Explain the returned information clearly.
If a field is missing, say that the information
is not available in the database.

This application provides educational information,
not a substitute for professional medical care.
"""


# --------------------------------------------------
# 5. Create the tool / Python function
# --------------------------------------------------

def get_medical_info(disease_name: str) -> Optional[dict]:
    """Find a disease in the pharma_database list."""

    if not isinstance(disease_name, str):
        return None

    disease_name = disease_name.strip().casefold()

    diseases = medical_DB.get("pharma_database", [])

    for information in diseases:
        if information.get("disease", "").strip().casefold() == disease_name:
            return information

    return None


# --------------------------------------------------
# 6. Streamlit interface
# --------------------------------------------------

st.title("💊 Pharma AI")
st.subheader("Medical Information Assistant")

st.write(
    "Enter a disease name to explore information "
    "available in the medical database."
)

st.caption(
    "Educational information only. Not a diagnosis "
    "or a substitute for professional medical advice."
)

disease_name = st.text_input("Enter a disease name:")




# --------------------------------------------------
# 7. Run Pharma AI
# --------------------------------------------------

if st.button("Get Medical Information", type="primary"):

    if not disease_name.strip():
        st.warning("Please enter a disease name.")

    else:
        name = disease_name.strip()
        medical_info = get_medical_info(name)

        try:
            with st.spinner("Retrieving medical information..."):

                if medical_info is not None:
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=(
                            f"Disease: {name}\n"
                            f"Database information:\n"
                            f"{json.dumps(medical_info, ensure_ascii=False)}\n"
                            "Explain only the information provided "
                            "in this database record. Do not add "
                            "unsupported medical claims."
                        ),
                        config=types.GenerateContentConfig(
                            temperature=0.2,
                        ),
                    )

                    st.markdown("### Medical Information")
                    st.write(
                        response.text or "No text response returned."
                    )

                else:
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=(
                            f"Provide general educational information "
                            f"about {name}. Explain common symptoms, "
                            "possible causes, and when professional "
                            "medical care may be needed. Do not diagnose "
                            "the user or prescribe medication. Make "
                            "clear that this information is general "
                            "and may require verification."
                        ),
                        config=types.GenerateContentConfig(
                            temperature=0.2,
                        ),
                    )

                    st.info(
                        "This disease is not in the Pharma database. "
                        "The following is general information from "
                        "Gemini, not a verified database record."
                    )
                    st.markdown("### General Medical Information")
                    st.write(
                        response.text or "No text response returned."
                    )

        except Exception as error:
            st.error("Gemini request failed.")
            st.caption(f"{type(error).__name__}: {error}")
