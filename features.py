import re
from datetime import datetime
from dateutil import parser
# SKILLS (can expand later)
SKILLS = [
    "python", "java", "sql", "machine learning", "deep learning",
    "nlp", "pandas", "numpy", "tensorflow", "pytorch",
    "docker", "kubernetes", "aws", "azure", "gcp",
    "fastapi", "django", "flask", "spark", "hadoop"
]

def extract_skills(text):
    text = text.lower()
    return list(set([s for s in SKILLS if s in text]))

# CLEAN TEXT (for experience)
def clean_text(text):
    text = text.lower()

    # fix broken numbers: 0 6 → 06
    text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

    # fix broken words: P r e s e n t → present
    text = re.sub(r'(\b\w\b\s*){3,}', lambda m: m.group(0).replace(" ", ""), text)

    text = text.replace("\n", " ")
    text = re.sub(r'[–—−]', '-', text)

    text = text.replace("to", "-")
    text = text.replace("till now", "present")
    text = text.replace("current", "present")

    return text

# SAFE DATE PARSER
def parse_date_safe(date_str):
    try:
        if "present" in date_str:
            return datetime.now()
        return parser.parse(date_str, fuzzy=True)
    except:
        return None

# DATE RANGE EXTRACTOR
def extract_date_ranges(text):
    patterns = [
        r'([a-zA-Z]{3,9}\s+\d{4})\s*-\s*([a-zA-Z]{3,9}\s+\d{4}|present)',
        r'(\d{1,2}\s*/\s*\d{4})\s*-\s*(\d{1,2}\s*/\s*\d{4}|present)',
        r'(\d{4})\s*-\s*(\d{4}|present)',
    ]

    ranges = []

    for pattern in patterns:
        matches = re.findall(pattern, text)
        for start, end in matches:
            ranges.append((start.strip(), end.strip()))

    return ranges

# MERGE OVERLAPPING JOBS
def merge_ranges(ranges):
    parsed = []

    for start, end in ranges:
        s = parse_date_safe(start)
        e = parse_date_safe(end)

        if s and e and s < e:
            parsed.append((s, e))

    if not parsed:
        return []

    parsed.sort(key=lambda x: x[0])
    merged = [parsed[0]]

    for current in parsed[1:]:
        last = merged[-1]

        if current[0] <= last[1]:
            merged[-1] = (last[0], max(last[1], current[1]))
        else:
            merged.append(current)

    return merged

# CALCULATE EXPERIENCE
def calculate_experience(ranges):
    total_months = 0

    for start, end in ranges:
        diff = (end.year - start.year) * 12 + (end.month - start.month)
        if diff > 0:
            total_months += diff

    return round(total_months / 12, 2)

# NUMERIC EXPERIENCE
def extract_numeric_exp(text):
    matches = re.findall(r'(\d+(?:\.\d+)?)\s*\+?\s*(year|years|yr|yrs)', text)
    return sum([float(m[0]) for m in matches]) if matches else 0

# FINAL FUNCTION
def extract_experience(text):
    text = clean_text(text)

    numeric_exp = extract_numeric_exp(text)

    ranges = extract_date_ranges(text)
    merged = merge_ranges(ranges)
    date_exp = calculate_experience(merged)

    return round(max(numeric_exp, date_exp), 2)