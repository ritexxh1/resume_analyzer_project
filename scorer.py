from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

def calculate_similarity_score(resume_text, jd_text):
    """Calculates the cosine similarity between resume and JD."""
    
    # 1. Combine texts for vectorization
    texts = [resume_text, jd_text]
    
    # 2. Vectorization using TF-IDF
    # TfidfVectorizer converts text into a matrix of weighted token counts
    # Using 'english' stop words helps focus on keywords
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(texts)
    
    # 3. Calculate Cosine Similarity
    # Compare the first vector (resume) with the second (JD)
    cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    
    # 4. Return the match score (as a percentage)
    return round(cosine_sim * 100, 2)

# --------------------------------------------------------------------------

def get_skill_gaps(resume_skill_content, jd_text):
    """
    Analyzes resume and JD content against a defined list of target skills 
    to find matched and missing skills.
    """
    
    # 1. Define a comprehensive list of relevant skills (Extend this list for better accuracy)
    all_target_skills = [
    # Existing technical and core skills:
    'python', 'salesforce', 'cloud architecture', 'aws', 'azure', 
    'sql', 'java', 'networking', 'security', 'data analysis',
    
    # New Sales/Strategy/Business Skills:
    'presales', 'solution design', 'negotiation', 'leadership', 
    'quota attainment', 'pipeline management', 'crm', 'saas', 
    'client relationship', 'business development', 'technical selling', 
    'proof of concept', 'api integration', 'project management', 'agile' 
]
    
    # 2. Clean and tokenize the resume and JD content for case-insensitive comparison
    # We use a set of unique words to speed up lookups
    resume_tokens = set(re.findall(r'\b\w+\b', resume_skill_content.lower()))
    jd_tokens = set(re.findall(r'\b\w+\b', jd_text.lower()))
    
    matched_skills = []
    missing_skills = [] 

    # 3. Iterate through the target skills list
    for skill in all_target_skills:
        # Simple Check 1: Check if the whole skill phrase is in the JD text
        is_in_jd_text = skill in jd_text.lower()
        
        # Simple Check 2: Check if the whole skill phrase is in the resume content
        is_in_resume_text = skill in resume_skill_content.lower()
        
        # Fallback Check: If the skill is a single word, check against tokens
        if len(skill.split()) == 1:
             is_in_jd_text = is_in_jd_text or (skill in jd_tokens)
             is_in_resume_text = is_in_resume_text or (skill in resume_tokens)
        
        
        if is_in_resume_text and is_in_jd_text:
            matched_skills.append(skill.title())
        elif is_in_jd_text and not is_in_resume_text:
            missing_skills.append(skill.title())
            
    # Remove any potential duplicates and return
    return list(set(matched_skills)), list(set(missing_skills))