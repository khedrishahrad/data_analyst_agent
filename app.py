import streamlit as st
import pandas as pd
from analyst_agent import generate_pandas_code, execute_generated_code, explain_result, MODEL_NAME

st.set_page_config(page_title="AI Data Analyst Agent", layout="wide")

st.title("AI Data Analyst Agent")
st.markdown("""Upload a CSV, ask a question about the data, and the agent will generate pandas code to answer it.""")

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

df = None
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.subheader("Preview (first 5 rows)")
        st.dataframe(df.head())

        st.subheader("Columns and dtypes")
        info = pd.DataFrame({"column": df.columns, "dtype": [str(t) for t in df.dtypes]})
        st.table(info)
    except Exception as e:
        st.error(f"Failed to read CSV: {e}")

st.markdown("---")
question = st.text_input("Ask a question about the data (natural language)")

if st.button("Analyze"):
    if df is None:
        st.error("Please upload a CSV file first.")
    elif not question or question.strip() == "":
        st.error("Please enter a question.")
    else:
        with st.spinner("Generating pandas code..."):
            code = generate_pandas_code(df, question)

        st.subheader("Generated pandas code")
        st.code(code, language="python")

        with st.spinner("Executing code..."):
            ok, exec_result = execute_generated_code(code, df)

        if not ok:
            st.error(f"Execution error: {exec_result}")
        else:
            st.subheader("Result")
            # Display result depending on its type
            if isinstance(exec_result, (pd.DataFrame, pd.Series)):
                st.dataframe(exec_result)
            else:
                st.write(exec_result)

            # Explanation
            with st.spinner("Generating explanation..."):
                explanation = explain_result(question, code, exec_result)

            st.subheader("Explanation")
            st.write(explanation)

st.markdown("---")
st.caption(f"Model: {MODEL_NAME}")
