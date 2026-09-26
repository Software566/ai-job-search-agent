from io import BytesIO

from pypdf import PdfReader
class ResumeParser:

    def extract_text(self, file_input) -> str:

        if isinstance(file_input, bytes):

            reader = PdfReader(
                BytesIO(file_input)
            )

        else:

            reader = PdfReader(
                str(file_input)
            )

        extracted_text = []

        for page in reader.pages:

            text = page.extract_text()

            if text:
                extracted_text.append(text)

        return "\n".join(extracted_text)