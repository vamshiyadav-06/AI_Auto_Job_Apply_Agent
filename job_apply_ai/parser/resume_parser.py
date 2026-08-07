import pdfplumber


def extract_resume_text(pdf_source):
    """Return text from a PDF path or an uploaded file-like object."""
    text = ""

    with pdfplumber.open(pdf_source) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text


if __name__ == "__main__":
    text = extract_resume_text("resume.pdf")

    print("\n===== RESUME TEXT =====\n")
    print(text)
