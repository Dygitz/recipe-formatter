import os
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import tempfile
from utils.pdf_processor import extract_text_from_pdf
from utils.image_processor import extract_text_from_image
from utils.llm_processor import process_recipe_text
from utils.pdf_generator import generate_recipe_pdf

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "supersecretkey")

# Configure upload folder (using temp dir for simplicity in this example, or a specific folder)
UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}
# Allow up to 16MB uploads (images can be large)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    if 'recipe_source' not in request.files or 'recipe_image' not in request.files:
        flash('No file part')
        return redirect(request.url)
    
    source_file = request.files['recipe_source']  # Can be PDF or Image
    image_file = request.files['recipe_image']     # Display image for PDF
    
    if source_file.filename == '' or image_file.filename == '':
        flash('No selected file')
        return redirect(request.url)
    
    if source_file and allowed_file(source_file.filename) and image_file and allowed_file(image_file.filename):
        # Save files temporarily
        source_path = os.path.join(UPLOAD_FOLDER, secure_filename(source_file.filename))
        image_path = os.path.join(UPLOAD_FOLDER, secure_filename(image_file.filename))
        
        source_file.save(source_path)
        image_file.save(image_path)
        
        try:
            # 1. Extract text based on file type
            file_extension = source_file.filename.rsplit('.', 1)[1].lower()
            
            if file_extension == 'pdf':
                raw_text = extract_text_from_pdf(source_path)
            else:  # Image file (png, jpg, jpeg)
                raw_text = extract_text_from_image(source_path)
            
            # 2. Process with LLM
            recipe_data = process_recipe_text(raw_text)
            
            # 3. Generate PDF
            output_filename = f"formatted_{secure_filename(source_file.filename).rsplit('.', 1)[0]}.pdf"
            output_path = os.path.join(UPLOAD_FOLDER, output_filename)
            
            generate_recipe_pdf(recipe_data, image_path, output_path)
            
            response = send_file(output_path, as_attachment=True)
            response.set_cookie('download_started', 'true', max_age=60) # Cookie expires in 60s
            return response
            
        except Exception as e:
            flash(f"An error occurred: {str(e)}")
            return redirect(url_for('index'))
        finally:
            # Cleanup could happen here, but for now we leave temp files or rely on OS cleanup
            pass
            
    else:
        flash('Allowed file types are pdf, png, jpg, jpeg')
        return redirect(request.url)

if __name__ == '__main__':
    app.run(debug=True)
