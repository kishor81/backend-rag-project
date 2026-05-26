import pdfplumber


def extract_pdf_text(file_path: str) -> str:
    text: str = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            extracted: str | None = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text