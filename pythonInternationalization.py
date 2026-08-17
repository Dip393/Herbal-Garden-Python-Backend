from flask import Flask, jsonify, request
import argostranslate.package
import argostranslate.translate
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

#Routes are defined like this @app.route(path)
#these path can be accessed using "serverurl:port/path"
@app.route('/')
def home():
    return """
        Welcome!! Now try accessing opening 
        <a href="http://127.0.0.1:5000/api/translate?text=Hello%20World&from_code=en&to_code=bn">this link</a>
        to translate 'Hello World' from English to Spanish.
        It will return a json output with translated text
    """

@app.route('/api/translate', methods=['GET'])
def translate_text():
    # Get the query parameters from the URL
    text = request.args.get('text')
    from_code = request.args.get('from_code')
    to_code = request.args.get('to_code')
    print(text)
    # Check if the required parameters are present
    if not text or not from_code or not to_code:
        return jsonify({"error": "Missing 'text', 'from_code', or 'to_code' parameters"}), 400

    try:
        # Translate the text using Argos Translate
        translated_text = argostranslate.translate.translate(text, from_code, to_code)

        return jsonify({
            "original_text": text,
            "translated_text": translated_text,
            "source_language": from_code,
            "target_language": to_code
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
if __name__ == '__main__':
    app.run(debug=True)
