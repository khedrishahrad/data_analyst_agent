import os
import re
import json
import pandas as pd
from typing import Tuple, Any
import openai
from dotenv import load_dotenv

MODEL_NAME = "gpt-4o-mini"

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")


def _build_prompt(df: pd.DataFrame, question: str) -> str:
    cols = list(df.columns)
    dtypes = {c: str(t) for c, t in zip(df.columns, df.dtypes)}
    head = df.head(5).to_dict(orient="records")

    prompt = (
        "You are an assistant that generates Python pandas code only. "
        "Do NOT include any explanation, markdown, or code fences. "
        "Return only valid Python code that assigns the final answer to a variable named `result`."
        "\n\n"
    )
    prompt += f"Columns: {json.dumps(cols)}\n"
    prompt += f"Dtypes: {json.dumps(dtypes)}\n"
    prompt += f"FirstRows: {json.dumps(head)}\n"
    prompt += f"Question: {question}\n"
    prompt += (
        "The generated code can use pandas (imported as pd) and the DataFrame variable `df` provided. "
        "Do not call external resources or use file operations."
    )
    return prompt


def generate_pandas_code(df: pd.DataFrame, question: str) -> str:
    prompt = _build_prompt(df, question)

    response = openai.ChatCompletion.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You generate pandas code only."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=800,
    )

    text = response["choices"][0]["message"]["content"].strip()
    # Ensure no fences or explanations
    # Remove triple backticks if any
    text = re.sub(r"^```(?:python)?\n", "", text)
    text = re.sub(r"\n```$", "", text)

    return text


_unsafe_patterns = [
    r"\bimport\b",
    r"\bopen\s*\(",
    r"\bos\.\b",
    r"\bsys\.\b",
    r"\bsubprocess\b",
    r"\beval\s*\(",
    r"\bexec\s*\(",
    r"__",
    r"read_csv",
    r"to_csv",
    r"\brequests\b",
    r"\bsocket\b",
    r"\bshutil\b",
    r"\bpathlib\b",
    r"\bglob\b",
]


def _is_safe(code: str) -> Tuple[bool, str]:
    lower = code
    for pat in _unsafe_patterns:
        if re.search(pat, lower):
            return False, f"Unsafe pattern detected: {pat}"
    return True, ""


def execute_generated_code(code: str, df: pd.DataFrame) -> Tuple[bool, Any]:
    ok, reason = _is_safe(code)
    if not ok:
        return False, reason

    # Prepare restricted environment
    safe_globals = {"pd": pd, "df": df}
    safe_locals = {}

    try:
        exec(code, safe_globals, safe_locals)
    except Exception as e:
        return False, f"Execution error: {e}"

    # result can be in locals or globals
    if "result" in safe_locals:
        return True, safe_locals["result"]
    if "result" in safe_globals:
        return True, safe_globals["result"]

    return False, "The generated code did not set a variable named `result`."


def explain_result(question: str, code: str, result: Any) -> str:
    prompt = (
        f"You are a helpful analyst. In <=5 sentences, explain the result of the analysis for the business user.\n"
        f"Question: {question}\n"
        f"Code: {code}\n"
        f"Result: {str(result)}\n"
        "Keep explanation short, business-friendly, no technical details."
    )

    response = openai.ChatCompletion.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are a concise business analyst."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=150,
    )

    text = response["choices"][0]["message"]["content"].strip()
    # Truncate to 5 sentences
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(sentences[:5]).strip()
