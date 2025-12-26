import os
from pypdf import PdfReader

def extract_text_from_pdfs(directory):
    pdf_files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for pdf_file in pdf_files:
        print(f"--- {pdf_file} ---")
        try:
            reader = PdfReader(os.path.join(directory, pdf_file))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            print(text)
        except Exception as e:
            print(f"Error reading {pdf_file}: {e}")
        print("\n")

if __name__ == "__main__":
    extract_text_from_pdfs("/Users/pablom/Documents/Equipo editorial")
