import os
import io
import pdfplumber
from docx import Document
import tempfile
import traceback

def extract_text_from_pdf(uploaded_file):
    """Extracts text from a PDF file using pdfplumber via an in-memory buffer."""
    text = ""
    try:
        # CRITICAL: Reset file pointer to the beginning
        uploaded_file.seek(0)
        
        # Read the file's content bytes
        pdf_bytes = uploaded_file.read()
        
        # Wrap the bytes in an in-memory buffer for pdfplumber
        pdf_file_like = io.BytesIO(pdf_bytes) 
        
        with pdfplumber.open(pdf_file_like) as pdf:
            for page in pdf.pages:
                # Use a common x_tolerance to handle slight column shifts
                page_text = page.extract_text(x_tolerance=1)
                if page_text:
                    text += page_text + "\n"
                
    except Exception as e:
        # This will force the error to the terminal for debugging
        print(f"\n--- PDF PARSING ERROR ---")
        print(f"Error for file: {uploaded_file.name}")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {e}")
        traceback.print_exc()
        print(f"--------------------------\n")
        return None
        
    return text.strip()

def extract_text_from_docx(uploaded_file):
    """
    Extracts text from a DOCX file using python-docx via an in-memory buffer.
    """
    text = ""
    try:
        # 1. Rewind the uploaded file to the start
        uploaded_file.seek(0)
        
        # 2. Read the file's content bytes
        file_content_bytes = uploaded_file.read()
        
        # 3. Wrap the bytes in an in-memory file object
        docx_file_like = io.BytesIO(file_content_bytes)

        # 4. Read the document directly from the in-memory object
        document = Document(docx_file_like)
        
        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"
            
    except Exception as e:
        # --- CRITICAL NEW DEBUGGING CODE ---
        # Print the error message itself directly to the terminal
        print("\n--- FINAL DOCX DEBUG: EXCEPTION MESSAGE START ---")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {e}")
        traceback.print_exc() 
        print("--- FINAL DOCX DEBUG: EXCEPTION MESSAGE END ---\n")
        # ----------------------------------------------------
        return None
        
    return text.strip()

def get_resume_text(uploaded_file):
    """Main function to determine file type and extract text."""
    if uploaded_file is None:
        print("Error: Received NoneType for uploaded_file.")
        return None

    file_extension = os.path.splitext(uploaded_file.name)[1].lower()
    
    # --- CRITICAL FIX: Ensure pointer is at 0 before passing to specific parser ---
    try:
        uploaded_file.seek(0)
    except:
        # File object might not support seek (e.g., if it's already consumed)
        pass 
        
    if file_extension == '.pdf':
        return extract_text_from_pdf(uploaded_file)
    elif file_extension == '.docx':
        return extract_text_from_docx(uploaded_file)
    elif file_extension == '.txt':
        # Simple text file reading
        # ... (keep existing logic) ...
        try:
            uploaded_file.seek(0)
            return uploaded_file.read().decode('utf-8').strip()
        except Exception as e:
            print(f"Error processing TXT: {e}") 
            return None
    else:
        print(f"Unsupported file type: {file_extension}")
        return None
# --- TESTING EXAMPLE ---
if __name__ == "__main__":
    # NOTE: You will need to replace these with actual file paths
    # Create a small 'test.txt' file for a quick test
    
    # 1. Test a PDF (Replace with your PDF path)
    # pdf_path = 'sample_resume.pdf'
    # pdf_text = get_resume_text(pdf_path)
    # print(f"\n--- PDF TEXT START ---\n{pdf_text[:500]}...")
    
    # 2. Test a DOCX (Replace with your DOCX path)
    # docx_path = 'sample_resume.docx'
    # docx_text = get_resume_text(docx_path)
    # print(f"\n--- DOCX TEXT START ---\n{docx_text[:500]}...")

    # 3. Test a TXT
    txt_path = 'test.txt' 
    if not os.path.exists(txt_path):
        with open(txt_path, 'w') as f:
            f.write("John Doe\nEmail: john@example.com\nSkills: Python, SQL")
            
    txt_text = get_resume_text(txt_path)
    print(f"\n--- TXT TEXT START ---\n{txt_text}")