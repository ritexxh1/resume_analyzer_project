import streamlit as st
import pandas as pd
from parser import get_resume_text 
from preprocessor import preprocess_text
from extractor import extract_contact_info, extract_sections, get_skills_from_section # <-- CHECK THESE
from scorer import calculate_similarity_score, get_skill_gaps # <-- CHECK THESE

st.title("📄 Resume Analyzer & Job Matcher")
st.markdown("""
Welcome to the **AI Resume Matcher**.
Paste the target Job Description (JD) and upload a resume (PDF or DOCX) to get an instant match score and skill gap analysis.
""")
# User input: Job Description
jd_text = st.text_area("Paste the Job Description (JD) here:", height=200)

# User input: Resume upload
uploaded_file = st.file_uploader("Upload Resume (PDF or DOCX):", type=["pdf", "docx"])

# --- CRITICAL FIX: Wrap ALL processing logic in a single, robust check ---
if uploaded_file is not None and len(jd_text.strip()) > 0:

    st.success("Inputs received! Processing starts now.")
    #st.write("DEBUG: JD Text Length:", len(jd_text))
    #st.write("DEBUG: Uploaded File Name:", uploaded_file.name)
    
    with st.spinner('Analyzing Resume...'):
        
        # --- CRITICAL CHANGE: Use a try/except block to catch the parsing error ---
        try:
            resume_text = get_resume_text(uploaded_file)
        except Exception as e:
            # If an unhandled exception occurs in parser.py, display it directly in the browser
            st.error("FATAL PARSING ERROR! Details below:")
            st.exception(e) # This forces Streamlit to show the full Python Traceback
            resume_text = None

        if resume_text:
            # 1. Cleaning and Scoring
            clean_resume_text = preprocess_text(resume_text)
            clean_jd_text = preprocess_text(jd_text)
            match_score = calculate_similarity_score(clean_resume_text, clean_jd_text)
            
            # 2. Extraction
            extracted_info = extract_contact_info(resume_text) 
            sections = extract_sections(resume_text)
            
            # 3. Skill Gap Analysis (Requires skills content from extractor)
            resume_skill_content = get_skills_from_section(sections)
            # Use the JD raw text here, as the scorer handles the cleaning
            matched_skills, missing_skills = get_skill_gaps(resume_skill_content, jd_text)
            
            
            # ----------------------------------------------------
            # --- FRONTEND DISPLAY AND FORMATTING START ---
            # ----------------------------------------------------
            
            st.markdown("---")
            st.header("✨ Comprehensive Analysis")
            
            # --- Row 1: Match Score and Job Role (Formatting) ---
            score_col, role_col = st.columns([1, 2])
            
            with score_col:
                # Metric for the main score
                st.metric(label="Overall Match Score", value=f"{match_score:.2f}%")
                st.progress(match_score / 100, text="Score Progress")
                
            with role_col:
                # Job Role Detection Feature
                job_role = extracted_info.get('job_role', 'N/A')
                st.subheader(f"Extracted Role: :blue[{job_role}]")
                st.json({
                    'Name': extracted_info.get('name', 'N/A'),
                    'Email': extracted_info.get('email', 'N/A'),
                    'Phone': extracted_info.get('phone', 'N/A'),
                })
                
            st.markdown("---")
            
            
            # --- Row 2: Skill Gaps (Skill Matching Feature) ---
            st.header("🎯 Skill Gap Analysis")

            tab1, tab2, tab3 = st.tabs(["✅ Matched Skills", "❌ Missing Skills", "📚 Full Section Breakdown"])
            
            with tab1:
                st.markdown(f"**{len(matched_skills)} Relevant Skills Found in Both Resume and JD**")
                st.success(", ".join(matched_skills))
                
            with tab2:
                st.markdown(f"**{len(missing_skills)} Skills Found in JD but Missing from Resume**")
                st.warning(", ".join(missing_skills))
                
            with tab3:
                # Display the structured resume content (Formatting)
                st.subheader("Resume Section Breakdown")
                df_sections = pd.DataFrame(list(sections.items()), columns=['Section', 'Content Preview'])
                df_sections['Content Preview'] = df_sections['Content Preview'].str[:250] + "..."
                st.dataframe(df_sections, use_container_width=True)

        else:
            st.error("ERROR: File Parsing Failed! Check the terminal for details.")

# --- PROCESSING BLOCK END ---
else:
    # Optional: Give the user feedback on what to do
    if uploaded_file is None and len(jd_text.strip()) > 0:
        st.info("Please upload a resume file (PDF or DOCX) to start the analysis.")
    elif uploaded_file is not None and len(jd_text.strip()) == 0:
        st.info("Please paste the Job Description to start the analysis.")
    elif uploaded_file is None and len(jd_text.strip()) == 0:
        st.info("Upload a resume and paste a Job Description to begin.")