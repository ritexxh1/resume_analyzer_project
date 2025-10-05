import re
# from nltk.corpus import stopwords # Import is handled inside the function, or globally if you prefer

# Note: While NLTK stopwords are useful, we often skip stop word removal 
# before spaCy's NER to help it better understand sentence context. 
# We'll stick to basic cleaning here.

def preprocess_text(text):
    """Cleans and normalizes the raw resume text."""
    if not text:
        return ""

    # 1. Normalize Case (Crucial for consistent matching)
    text = text.lower()

    # 2. Handle Hyphenation (merges words split by a newline)
    text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
    
    # 3. Remove Special Characters (keeping basic punctuation for now)
    # This removes non-letter/number characters, except for periods, commas, and hyphens.
    text = re.sub(r'[^\w\s.,-]', ' ', text) 

    # 4. Normalize Whitespace (removes multiple spaces, tabs, and newlines)
    text = re.sub(r'\s+', ' ', text)
    
    # 5. Trim leading/trailing whitespace
    return text.strip()

# Example integration:
# from parser import get_resume_text
# raw_text = get_resume_text('sample_resume.pdf')
# clean_text = preprocess_text(raw_text)
# print(clean_text)