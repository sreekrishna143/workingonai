import os
import uuid
import re
import openpyxl
import pandas as pd
import streamlit as st
import google.generativeai as genai

# ---------------------------------------------------------
# Utility Functions
# ---------------------------------------------------------

def read_csv_to_string(file_path):
    encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("Cannot read CSV with common encodings")


def extract_code_blocks(text):
    blocks = re.findall(r"```(.*?)```", text, re.DOTALL)
    cleaned = []
    for b in blocks:
        cleaned.append(b.lstrip("python").strip())
    return cleaned


def save_to_py(code_strings, filename):
    with open(filename, "w", encoding="utf-8") as f:
        for s in code_strings:
            f.write(s + "\n")


def load_data(uploaded_file, file_name):
    try:
        if uploaded_file.size == 0:
            st.error("Uploaded file is empty.")
            return None, None

        ext = uploaded_file.name.split(".")[-1].lower()

        if ext == "xlsx":
            df = pd.read_excel(uploaded_file)
        else:
            try:
                df = pd.read_csv(uploaded_file, encoding="utf-8", delimiter=csv_delimiter)
            except:
                df = pd.read_csv(uploaded_file, encoding="utf-8", sep=None, engine="python")

        if df.empty:
            st.error("No data found in the uploaded file.")
            return None, None

        os.makedirs("datasets", exist_ok=True)
        dataset_path = f"datasets/{file_name}.csv"
        df.to_csv(dataset_path, index=False)

        return df, read_csv_to_string(dataset_path)

    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None, None


# ---------------------------------------------------------
# Gemini LLM Function
# ---------------------------------------------------------

def get_genai_response(api_key, prompt):
    try:
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            generation_config={
                "temperature": 0.4,
                "max_output_tokens": 4000
            }
        )

        response = model.generate_content(prompt)
        return response.text if hasattr(response, "text") else ""

    except Exception as e:
        st.error(f"Gemini API Error: {e}")
        return ""


# ---------------------------------------------------------
# Streamlit App
# ---------------------------------------------------------

st.set_page_config(page_title="GenAI Visualization Builder", layout="wide")

st.title("📊 GenAI → Automatic Visualization Generator")
st.caption("Upload dataset → See summary → Describe plot → AI generates & executes Python code.")

# Sidebar Upload
with st.sidebar:
    uploaded_file = st.file_uploader("Upload CSV or Excel File")
    csv_delimiter = st.radio("CSV Delimiter", (",", ";"))
    st.markdown("---")

if uploaded_file is not None:

    unique = str(uuid.uuid4())
    df, df_str = load_data(uploaded_file, unique)

    api_key = st.secrets["genai_key"]["GENAI_API_KEY"]

    if df is not None:
        st.subheader("Dataset Preview (first 5 rows)")
        st.dataframe(df.head())

        # ---------------------------------------------------------
        # ✅ NEW FEATURE: DATASET SUMMARIZATION IN SIDEBAR
        # ---------------------------------------------------------
        with st.sidebar:
            st.subheader("📘 Dataset Summary")

        summary_prompt = f"""
You are a data analyst.

The user has uploaded a dataset.

Provide a **clear, concise summary** including:
- What the dataset contains
- Key columns
- Statistical insights (if numeric)
- Possible patterns or anomalies
- What kinds of visualizations might be useful

Dataset sample:
{df_str[:600]}
"""

        dataset_summary = get_genai_response(api_key, summary_prompt)

        with st.sidebar:
            st.write(dataset_summary)
            st.markdown("---")

        # ---------------------------------------------------------
        # Visualization Prompt
        # ---------------------------------------------------------
        plot_description = st.text_area("Describe the visualization you want")

        if st.button("Generate Plot"):
            # -----------------------
            # Generate plotting code
            # -----------------------
            prompt = f"""
You are a Python data visualization generator.

Dataset sample:
{df_str[:250]}

User request:
{plot_description}

✅ Generate complete Python code that:
- imports pandas & matplotlib
- loads: datasets/{unique}.csv
- creates the exact visualization requested
- saves output to: generated_plots/{unique}.png
- displays the plot with plt.show()

⚠️ Output ONLY Python code. No markdown, no backticks.
"""

            ai_code = get_genai_response(api_key, prompt)

            # Extract code
            code_blocks = extract_code_blocks(ai_code)
            if not code_blocks:
                code_blocks = [ai_code]  # fallback

            save_to_py(code_blocks, "plotter.py")

            st.subheader("Generated Python Code")
            st.code(open("plotter.py").read())

            # ---------------------------
            # EXECUTE THE GENERATED CODE
            # ---------------------------

            os.makedirs("generated_plots", exist_ok=True)

            try:
                exec_globals = {}
                exec(open("plotter.py").read(), exec_globals)

                img_path = f"generated_plots/{unique}.png"

                if os.path.exists(img_path):
                    st.image(img_path, caption="✅ Generated Visualization")
                else:
                    st.warning("Plot executed, but image not found.")

            except Exception as e:
                st.error(f"Execution Error: {e}")
