from flask import Flask, jsonify, request
import argostranslate.package
import argostranslate.translate
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

def translate_field(field, from_code, to_code):
    """Helper function to translate individual fields."""
    if isinstance(field, str):
        return argostranslate.translate.translate(field, from_code, to_code)
    elif isinstance(field, list):
        # Translate each item in the list if it's a string
        return [translate_field(item, from_code, to_code) for item in field if isinstance(item, str)]
    return field  # Return as-is for unsupported types

@app.route('/translate', methods=['POST'])
def translate_text():
    data = request.json
    if not data or 'plantDetails' not in data or 'from_code' not in data or 'to_code' not in data:
        return jsonify({"error": "Missing 'plantDetails', 'from_code', or 'to_code' in request body"}), 400

    plant_details = data['plantDetails']
    from_code = data['from_code']
    to_code = data['to_code']

    # List of fields to translate
    fields_to_translate = [
        'plantType', 'description', 'medicinalUses',
        'category', 'composition', 'usageProcedure', 'cultivationMethods', 'precautions',
        'region', 'usageProcedure'
    ]

    translated_details = {}
    try:
        for field in fields_to_translate:
            if field in plant_details:
                translated_details[field] = translate_field(plant_details[field], from_code, to_code)
            else:
                translated_details[field] = plant_details.get(field)  # Copy field as-is if not found

        return jsonify({
            "translatedDetails": translated_details,
            "source_language": from_code,
            "target_language": to_code
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=9000)
