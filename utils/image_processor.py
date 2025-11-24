import easyocr

# Initialize the OCR reader globally (only once)
# We'll use English and German since the app supports both languages
reader = None

def get_reader():
    """
    Lazily initialize the EasyOCR reader to avoid startup delays.
    """
    global reader
    if reader is None:
        reader = easyocr.Reader(['en', 'de'], gpu=False)
    return reader

def extract_text_from_image(image_path):
    """
    Extracts text from an image using EasyOCR.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        str: Extracted text from the image
    """
    ocr_reader = get_reader()
    results = ocr_reader.readtext(image_path)
    
    # EasyOCR returns a list of tuples: (bbox, text, confidence)
    # We just want the text, joined with newlines
    text = '\n'.join([result[1] for result in results])
    
    return text
