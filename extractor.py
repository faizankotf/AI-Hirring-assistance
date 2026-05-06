from PyPDF2 import PdfReader

def extract_text(path):
    text = ""
    reader = PdfReader(path)

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text

    return text

