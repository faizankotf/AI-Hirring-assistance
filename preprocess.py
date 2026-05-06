# preprocess.py
import re
import spacy

nlp = spacy.load("en_core_web_sm")

def preprocess(text):
    text = text.lower()
    # keep numbers + useful symbols
    text = re.sub(r'[^a-zA-Z0-9/.\-+ ]', ' ', text)
    doc = nlp(text)
    tokens = []
    for t in doc:
        if not t.is_stop and not t.is_punct:
            tokens.append(t.lemma_)

    return " ".join(tokens)