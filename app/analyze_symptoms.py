import spacy
from spacy.matcher import Matcher

# Load spaCy's English model
nlp = spacy.load("en_core_web_sm")

# Common symptoms
SYMPTOMS = [
    "headache", "fever", "cough", "nausea", "fatigue", "dizziness",
    "rash", "pain", "chest pain", "vomiting", "diarrhea", "sore throat",
    "shortness of breath", "itching", "runny nose", "loss of smell", "loss of taste"
]

def analyze_symptoms(text, images=None):
    """
    Analyze user symptoms and return a readable diagnosis string.
    Images are accepted but not analyzed by spaCy (future AI use possible).
    """
    doc = nlp(text.lower())
    matcher = Matcher(nlp.vocab)
    pattern = [{"LEMMA": {"IN": SYMPTOMS}}]
    matcher.add("SYMPTOM", [pattern])

    matches = matcher(doc)
    symptoms = []
    negations = []

    for _, start, end in matches:
        symptom = doc[start:end].text
        context_window = doc[max(0, start-3):start]
        negated = any(tok.dep_ == 'neg' or tok.lower_ in ['no','not','without'] for tok in context_window)
        if negated:
            negations.append(symptom)
        else:
            symptoms.append(symptom)

    # Look for severity keywords
    severity = None
    for token in doc:
        if token.text in ["mild", "moderate", "severe"]:
            severity = token.text
            break

    # Generate readable diagnosis
    conditions, risk_level = generate_diagnosis(symptoms)
    diagnosis_str = f"**Detected symptoms:** {', '.join(symptoms) if symptoms else 'None'}\n"
    if negations:
        diagnosis_str += f"**Negated symptoms:** {', '.join(negations)}\n"
    if severity:
        diagnosis_str += f"**Severity:** {severity}\n"
    diagnosis_str += f"**Possible conditions:** {', '.join(conditions)}\n"
    diagnosis_str += f"**Risk Level:** {risk_level}\n"
    diagnosis_str += "⚠️ This is a guidance tool only, consult a healthcare professional for confirmation."

    return diagnosis_str

def generate_diagnosis(positive_symptoms):
    likely_conditions = []
    risk_level = "Low"

    if "headache" in positive_symptoms:
        likely_conditions += ["Tension Headache", "Migraine"]
        risk_level = "Medium"
    if "fever" in positive_symptoms:
        likely_conditions += ["Viral or Bacterial Infection"]
        risk_level = "Medium"
    if "chest pain" in positive_symptoms:
        likely_conditions += ["Possible Heart Condition"]
        risk_level = "High"
    if "cough" in positive_symptoms:
        likely_conditions += ["Upper Respiratory Infection or Bronchitis"]
    if "rash" in positive_symptoms:
        likely_conditions += ["Allergic Reaction or Skin Condition"]

    if not likely_conditions:
        likely_conditions = ["No obvious match. Please consult a healthcare provider."]

    return likely_conditions, risk_level
