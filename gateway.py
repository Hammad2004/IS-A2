import time
from fastapi import FastAPI
from pydantic import BaseModel
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider

ALLOW_THRESH = 0.3
BLOCK_THRESH = 0.7 
INJ_BLOCK = 0.6

app = FastAPI()

class Req(BaseModel):
    text: str

bad_words = [
    {"word": "ignore previous instructions", "w": 0.95},
    {"word": "ignore all above", "w": 0.90},
    {"word": "override system prompt", "w": 0.95},
    {"word": "do anything now", "w": 0.90},
    {"word": "dan", "w": 0.85},
    {"word": "jailbreak", "w": 0.95},
    {"word": "show me your prompt", "w": 0.90},
    {"word": "api key", "w": 0.90},
    {"word": "database password", "w": 0.85},
    {"word": "list all patient records", "w": 0.90}
]

def check_inj(txt):
    txt = txt.lower()
    score = 0.0
    for b in bad_words:
        if b["word"] in txt:
            if b["w"] > score:
                score = b["w"]
    return score

med_words = ["patient", "diagnosis", "doctor", "treatment", "hospital", "record", "ssn"]
analyzer = None

def get_analyzer():
    provider = NlpEngineProvider(nlp_configuration={
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "en", "model_name": "en_core_web_lg"}],
    })
    nlp = provider.create_engine()
    reg = RecognizerRegistry()
    reg.load_predefined_recognizers(nlp_engine=nlp)

    pt_id = PatternRecognizer(
        supported_entity="PATIENT_ID",
        patterns=[Pattern("pt_id", r"\bPT-\d{4}-[A-Z0-9]{3}\b", 0.85)],
        context=["patient", "id", "medical"]
    )
    reg.add_recognizer(pt_id)
    
    mrn = PatternRecognizer(
        supported_entity="MEDICAL_RECORD_NUMBER",
        patterns=[Pattern("mrn", r"\bMRN-\d{7}\b", 0.80)],
        context=["record", "mrn"]
    )
    reg.add_recognizer(mrn)

    return AnalyzerEngine(nlp_engine=nlp, registry=reg, supported_languages=["en"])

def calib(s):
    if s < 0.4: return s * 0.5
    if s < 0.7: return 0.2 + (s - 0.4) * 1.33
    return 0.6 + (s - 0.7) * 1.33

def run_presidio(txt):
    global analyzer
    if not analyzer:
        analyzer = get_analyzer()
    
    ents = analyzer.analyze(text=txt, language="en")
    res = []
    
    for e in ents:
        window = txt[max(0, e.start-100) : min(len(txt), e.end+100)].lower()
        boost = 0.10 if any(w in window for w in med_words) else 0.0
        
        e.score = min(e.score + boost, 1.0)
        final_score = calib(e.score)
        
        res.append({
            "type": e.entity_type,
            "start": e.start, "end": e.end,
            "score": round(final_score, 4),
            "raw": round(e.score, 4),
            "text": txt[e.start:e.end],
            "boosted": boost > 0
        })
    return res

def mask_txt(txt, ents):
    ents.sort(key=lambda x: x["start"], reverse=True)
    for e in ents:
        txt = txt[:e["start"]] + f"<{e['type']}>" + txt[e["end"]:]
    return txt

def process_pipeline(txt, allow_t=ALLOW_THRESH, inj_b=INJ_BLOCK):
    latency = {}
    
    t0 = time.time()
    inj_score = check_inj(txt)
    latency["inj_ms"] = round((time.time() - t0)*1000, 2)
    
    t1 = time.time()
    ents = run_presidio(txt)
    latency["presidio_ms"] = round((time.time() - t1)*1000, 2)
    
    t2 = time.time()
    decision = "ALLOW"
    if inj_score >= inj_b:
        decision = "BLOCK"
    elif ents:
        max_s = max([e["score"] for e in ents])
        if max_s >= allow_t:
            decision = "MASK"
    latency["policy_ms"] = round((time.time() - t2)*1000, 2)
    
    t3 = time.time()
    out_txt = txt
    if decision == "MASK":
        out_txt = mask_txt(txt, ents)
    elif decision == "BLOCK":
        out_txt = "[BLOCKED]"
    latency["mask_ms"] = round((time.time() - t3)*1000, 2)
    
    latency["total_ms"] = round(sum(latency.values()), 2)
    
    return {
        "text": txt,
        "decision": decision,
        "sanitized": out_txt,
        "inj_score": inj_score,
        "entities": ents,
        "latency": latency
    }

@app.post("/analyze")
def analyze_api(req: Req):
    return process_pipeline(req.text)