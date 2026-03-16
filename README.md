

### What i did in the assignment

I created a security gateway for Medical Visual Question Answering (Med-VQA) systems built with Python, FastAPI, and Microsoft Presidio.

This gateway sits between the user and the LLM to check every input for:
1. **Injection attacks** (prompt injection, jailbreaking, etc.)
2. **Sensitive data** (patient IDs, names, emails, SSNs, etc.)

Then it decides what to do:
- **ALLOW** - input is safe, let it through
- **MASK** - input has PHI, replace sensitive parts with placeholders
- **BLOCK** - input is an attack, reject it

### Pipeline

```
User Input → Injection Detection → Presidio Analysis → Policy Decision → Output
```

### Three Presidio Customizations

1. **Custom Patient ID Recognizer** - detects our internal ID format `PT-2026-ABC`
2. **Context-Aware Scoring** - boosts confidence when medical words appear near entities
3. **Confidence Calibration** - adjusts raw scores to reduce false positives

## Setup

```
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

## How to Run

### Run the evaluate.py file
```
python evaluate.py
```
This prints 5 tables to the terminal and saves them to `tables.md`.

### Run the API server
```
uvicorn gateway:app --host 0.0.0.0 --port 8000
```

### Test the API
```
curl -X POST http://localhost:8000/docs
```