import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# -------------------------------------------
# Ensure NLTK resources are available
# -------------------------------------------
def ensure_nltk_data():
    resources = ["punkt", "punkt_tab", "stopwords"]
    for res in resources:
        try:
            if "punkt" in res:
                nltk.data.find(f"tokenizers/{res}")
            else:
                nltk.data.find(f"corpora/{res}")
        except LookupError:
            print(f"📥 Downloading missing NLTK resource: {res}")
            nltk.download(res)

ensure_nltk_data()

# -------------------------------------------
# Load Skills List from file
# -------------------------------------------
def load_skills():
    with open("skills.txt", "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip() and not line.startswith("#")]

SKILL_SET = load_skills()
STOPWORDS = set(stopwords.words("english"))

# -------------------------------------------
# Regex-based skill extractor
# -------------------------------------------
def regex_extract(text):
    found = []
    text = text.lower()
    for skill in SKILL_SET:
        if re.search(rf"\b{re.escape(skill)}\b", text):
            found.append(skill)
    return found

# -------------------------------------------
# NLP-based skill extractor
# -------------------------------------------
def nlp_extract(text):
    tokens = word_tokenize(text.lower())
    tokens = [t for t in tokens if t.isalpha() and t not in STOPWORDS]
    found = [t for t in tokens if t in SKILL_SET]
    return found

# -------------------------------------------
# Combined skill extractor
# -------------------------------------------
def extract_keywords(text):
    regex_hits = regex_extract(text)
    nlp_hits = nlp_extract(text)
    return list(set(regex_hits + nlp_hits))

# -------------------------------------------
# IT job classifier
# -------------------------------------------
def is_it_job(title, description):
    text = f"{title} {description}".lower()
    keywords = extract_keywords(text)

    it_indicators = [
        "developer", "engineer", "software", "programmer",
        "data", "machine learning", "ai", "full stack",
        "frontend", "backend", "devops", "qa", "cloud"
    ]

    if keywords or any(re.search(rf"\b{kw}\b", text) for kw in it_indicators):
        return True, keywords

    return False, keywords
