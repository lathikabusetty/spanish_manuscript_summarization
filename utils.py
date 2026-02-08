import re

def clean_manuscript_text(text: str) -> str:
    text = re.sub(r'\n+', ' ', text)  # Replace newlines with space
    text = re.sub(r'Fol\.\s*\d+[a-z]?\.', '', text)  # Remove "Fol. 253a."
    text = re.sub(r'[^\wáéíóúüñÁÉÍÓÚÜÑ.,;:¡!¿?\- ]+', '', text)  # Remove weird characters
    text = re.sub(r'\s{2,}', ' ', text)  # Collapse extra spaces
    return text.strip()
