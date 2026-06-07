# AI Data Analyst Agent

A simple Streamlit app that turns natural-language questions about a CSV into pandas code executed locally.

This project demonstrates:
- natural language to pandas code generation
- LLM-powered data analysis
- basic guardrails for code execution
- business-friendly explanation generation

## Features
- Upload any CSV and preview the data
- Ask free-text questions about the data
- LLM generates pandas code that computes the answer and assigns it to `result`
- Safe execution sandbox with pattern-based checks
- Short, business-friendly explanation of the answer

## Project structure

```
ai-data-analyst-agent/
├── app.py
├── analyst_agent.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── sample_data/
    └── customers.csv
```

## Installation

1. Create and activate a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Add your OpenAI API key
```bash
cp .env.example .env
# edit .env and set OPENAI_API_KEY
```

## Run

```bash
streamlit run app.py
```

## Example questions
- Which segment has the highest average ATV?
- What is the average ATV by state?
- Which state has the highest total spend?
- How many customers are in each segment?
- What is the churn rate by segment?
- Which segment has the highest average number of orders?

## Limitations
- The code-safety checks are simple pattern matches and not a full sandbox.
- The LLM may still generate unexpected code; always review results.

## Future improvements
- Stronger static analysis or containerized execution for safety
- Support for more file formats
- Persistent session history and auth

## License
MIT
