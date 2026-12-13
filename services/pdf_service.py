from PyPDF2 import PdfReader


def extract_text_from_pdf(file_path):

    try:

        reader = PdfReader(file_path)

        text = []

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text.append(page_text)

        extracted_text = "\n".join(text).strip()

        if not extracted_text:
            raise ValueError(
                "No readable text was found in the PDF."
            )

        return extracted_text

    except Exception as error:

        raise ValueError(
            f"Unable to read PDF: {error}"
        )