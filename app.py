from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import logging
from extractor import extract_text_with_pages, extract_page
from summarizer_mt5 import summarize_text, generate_summary
from utils import clean_manuscript_text


# ✅ Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
if not os.path.isdir(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
    logging.info(f"Created upload folder at '{UPLOAD_FOLDER}'")

# ✅ Route: Full document + page-wise summaries
@app.route('/upload', methods=['POST'])
def upload_and_summarize():
    logging.info("Received request: /upload")

    if 'file' not in request.files:
        logging.warning("No file part in the request")
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files['file']
    if file.filename == '':
        logging.warning("No selected file")
        return jsonify({"error": "No selected file"}), 400

    try:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        logging.info(f"File saved at: {filepath}")

        page_texts = extract_text_with_pages(filepath)
        logging.info(f"Extracted text from {len(page_texts)} pages")

        page_summaries = {}
        full_text = ""

        for page, text in page_texts.items():
            summary = summarize_text(text)
            page_summaries[page] = summary
            full_text += " " + text
            logging.info(f"✅ Summarized {page}")

        full_summary = summarize_text(full_text)
        logging.info("✅ Full document summarized")

        return jsonify({
            "page_wise_summaries": page_summaries,
            "full_summary": full_summary
        })

    except Exception as e:
        logging.error("❌ Error during full document processing", exc_info=True)
        return jsonify({"error": "Something went wrong on the server.", "details": str(e)}), 500

# ✅ Route: Summarize a specific page
@app.route('/upload_page', methods=['POST'])
def summarize_single_page():
    logging.info("Received request: /upload_page")

    if 'file' not in request.files or 'page' not in request.form:
        logging.warning("Missing file or page number")
        return jsonify({"error": "File or page number missing"}), 400

    file = request.files['file']
    page_number = int(request.form['page']) - 1  # 0-based index

    if file.filename == '':
        logging.warning("No selected file")
        return jsonify({"error": "No selected file"}), 400

    try:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        logging.info(f"Saved file for single-page summary: {filepath} (Page {page_number + 1})")

        text = extract_page(filepath, page_number)

        if not text:
            logging.warning(f"No text found on page {page_number + 1}")
            return jsonify({"summary": "No text found on that page."})

        summary = summarize_text(text)
        logging.info(f"✅ Summarized Page {page_number + 1}")
        return jsonify({"summary": summary})

    except Exception as e:
        logging.error("❌ Error during single-page processing", exc_info=True)
        return jsonify({"error": "Server error", "details": str(e)}), 500

# ✅ NEW: Extract raw text only (no summary)
@app.route('/extract_page_text', methods=['POST'])
def extract_page_text():
    logging.info("Received request: /extract_page_text")

    if 'file' not in request.files or 'page' not in request.form:
        logging.warning("Missing file or page number")
        return jsonify({"error": "File or page number missing"}), 400

    file = request.files['file']
    page_number = int(request.form['page']) - 1

    if file.filename == '':
        logging.warning("No selected file")
        return jsonify({"error": "No selected file"}), 400

    try:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        logging.info(f"Saved file for text extraction: {filepath} (Page {page_number + 1})")

        text = extract_page(filepath, page_number)
        cleaned = clean_manuscript_text(text)


        if not text:
            logging.warning(f"No text found on page {page_number + 1}")
            return jsonify({"text": ""})

        logging.info(f"✅ Extracted text from Page {page_number + 1}")
        return jsonify({"text": cleaned})

    except Exception as e:
        logging.error("❌ Error during page text extraction", exc_info=True)
        return jsonify({"error": "Server error", "details": str(e)}), 500

# ✅ NEW: Summarize user-pasted text
@app.route('/summarize_text', methods=['POST'])
def summarize_text_api():
    logging.info("Received request: /summarize_text")
    data = request.get_json()
    text = data.get("text", "")

    if not text.strip():
        logging.warning("Empty text received for summarization")
        return jsonify({"error": "Empty text input"}), 400

    try:
        summary = summarize_text(text)
        logging.info("✅ Summarized user text")
        return jsonify({"summary": summary})

    except Exception as e:
        logging.error("❌ Error during summarization", exc_info=True)
        return jsonify({"error": "Server error", "details": str(e)}), 500

# ✅ Run Flask server
if __name__ == '__main__':
    logging.info("🚀 Starting Flask server on http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
