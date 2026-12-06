## 📌 Overview

**Pharma AI** bridges structured medical reference data with conversational AI explanations while minimizing unsupported clinical claims:

- **Database-Grounded Explanations:** When a queried condition matches an entry in `pharma1.json`, the app feeds that exact JSON record to Gemini (`gemini-3.8-flash` at `temperature=0.2`) with explicit instructions to explain *only* the provided fields.
- **Transparent Fallback Mode:** When a condition is outside `pharma1.json`, the app alerts the user with a clear banner before generating general educational context (symptoms, causes, and when to seek care) under strict non-diagnostic constraints.

---

## ✨ Key Features

- **Deterministic Record Retrieval:** Case-insensitive matching (`get_medical_info`) over the `pharma_database` list in `pharma1.json` with `Path(__file__).resolve().parent` path resolution.
- **Broad Clinical Coverage:** Includes **100+ structured disease profiles** spanning **18+ medical categories** (Cardiovascular, Respiratory, Neurological, Endocrine, Dermatology, Eye, Vector-Borne & Infectious, Autoimmune, Rare/Genetic, Liver, Blood, Heart, Mental Health, Oral Disease, Kidney, Pancreas, and Gallbladder).
- **Low-Hallucination Prompting:** Enforces `temperature=0.2` and explicit record-only constraints on matched queries so generated summaries stay faithful to the underlying JSON schema.
- **Startup & Runtime Resilience:** Validates file existence (`FileNotFoundError`) and JSON integrity (`JSONDecodeError`) at launch, and catches API exceptions cleanly in the Streamlit UI.

---

## 🧠 How It Works

```text
User Input (Disease Name)
         │
         ▼
get_medical_info(name) ──► Searches pharma1.json (case-insensitive)
         │
         ├─── [Match Found] ──────► Sends JSON record to gemini-3.8-flash (temp=0.2)
         │                          └─► Renders "Medical Information" (strictly grounded)
         │
         └─── [No Match] ─────────► Displays non-verified notice banner
                                    └─► Sends general educational prompt to gemini-3.8-flash
                                    └─► Renders "General Medical Information"
🗂️ Project Structure
Plaintext
.
├── pharmaAI.py              # Streamlit interface, DB loader, lookup function, and Gemini client
├── pharma1.json             # Structured JSON database under the "pharma_database" root key
└── .streamlit/
    └── secrets.toml         # Local Streamlit secrets configuration (GEMINI_API_KEY)
