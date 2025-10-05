import re
import spacy

# Load the downloaded spaCy model
nlp = spacy.load("en_core_web_sm")

def extract_job_role(text):
    # ... (Keep your existing job_role function as it is—it's decent for now)
    role_pattern = re.compile(
        r'(senior|lead|principal)?\s*(sales|pre-sales|solution|technical|IT)?\s*(engineer|architect|manager|consultant|developer|student)', 
        re.IGNORECASE
    )
    
    match = role_pattern.search(text[:500])
    if match:
        return match.group(0).title()
    return "Job Role N/A (Review Extractor)"

def extract_contact_info(text):
    """Uses regex for high-precision extraction of contact info and incorporates Job Role."""
    email = re.search(r'[\w\.-]+@[\w\.-]+', text)
    phone = re.search(r'(\+?\d{1,4}[-\.\s]?)?(\(?\d{3}\)?[-\.\s]?\d{3}[-\.\s]?\d{4})', text)
    
    # --- CRITICAL FIX FOR NAME ---
    # 1. Use simple text splitting to grab the candidate's name from the first line
    # (assuming name is always the very first line of a clean resume)
    first_line = text.split('\n')[0].strip()
    
    # 2. Use the first line as the name, then fall back to spaCy for filtering
    doc = nlp(first_line)
    
    # Prioritize the first person entity found in the top text, or use the whole line
    name = next((ent.text for ent in doc.ents if ent.label_ == 'PERSON'), first_line)

    # If the first line is too long, it's likely a title/heading, so fall back to N/A
    if len(name.split()) > 4:
        name = 'Name N/A (Too Long)'

    # -----------------------------
    
    return {
        'name': name.title(),
        'email': email.group(0) if email else 'N/A',
        'phone': phone.group(0) if phone else 'N/A',
        'job_role': extract_job_role(text)
    }

def extract_sections(text):
    """
    Splits the resume into key sections (Skills, Experience, Education) 
    using common headers and regex.
    """
    sections = {}
    # Define common headers (using regex for flexibility)
    # Added "Summary" and "Contact" as potential boundary markers
    header_pattern = re.compile(r'(skills|experience|education|projects|summary|contact|awards)\s*:', re.IGNORECASE)
    
    # Split text based on recognized headers
    parts = header_pattern.split(text)
    
    if len(parts) > 1:
        current_section = None
        for i, part in enumerate(parts):
            if i % 2 != 0: # This is a header (like 'skills')
                current_section = part.strip().lower()
            elif current_section: # This is the content for the previous header
                sections[current_section] = part.strip()
                current_section = None
                
    return sections

# --- NEW FUNCTION FOR SKILL MATCHING ---
def get_skills_from_section(sections):
    """
    Extracts skill keywords from the 'skills' section content.
    For this to be effective, you need a pre-defined list of thousands of skills.
    Here, we just return the raw skill section content for simplicity.
    """
    
    # Prioritize 'skills' section content
    skills_content = sections.get('skills', '')
    
    # If the 'skills' section is empty, look for 'summary'
    if not skills_content:
        skills_content = sections.get('summary', '')

    # NOTE: You would typically use NLP techniques (Tokenization, POS-tagging)
    # and a large dictionary of skills here.
    
    # For now, we return the content, which will be processed for matching later.
    return skills_content       