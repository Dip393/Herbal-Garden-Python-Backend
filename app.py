from flask import Flask, jsonify, request
import argostranslate.translate
from flask_cors import CORS
import os

app = Flask(__name__)

# Enable CORS
CORS(app)


def translate_field(field, from_code, to_code):
    """
    Helper function to translate individual fields.
    """

    if isinstance(field, str):
        return argostranslate.translate.translate(
            field,
            from_code,
            to_code
        )

    elif isinstance(field, list):
        return [
            translate_field(item, from_code, to_code)
            for item in field
            if isinstance(item, str)
        ]

    return field


@app.route('/translate', methods=['POST'])
def translate_text():

    data = request.get_json(silent=True)

    if (
        not data
        or 'plantDetails' not in data
        or 'from_code' not in data
        or 'to_code' not in data
    ):
        return jsonify({
            "error": "Missing 'plantDetails', 'from_code', or 'to_code' in request body"
        }), 400

    plant_details = data['plantDetails']
    from_code = data['from_code']
    to_code = data['to_code']

    fields_to_translate = [
        'plantType',
        'description',
        'medicinalUses',
        'category',
        'composition',
        'usageProcedure',
        'cultivationMethods',
        'precautions',
        'region'
    ]

    translated_details = {}

    try:

        for field in fields_to_translate:

            if field in plant_details:

                translated_details[field] = translate_field(
                    plant_details[field],
                    from_code,
                    to_code
                )

            else:

                translated_details[field] = plant_details.get(field)

        return jsonify({
            "translatedDetails": translated_details,
            "source_language": from_code,
            "target_language": to_code
        })

    except Exception as e:

        print("Translation error:", str(e))

        return jsonify({
            "error": str(e)
        }), 500


# Health check route
@app.route('/', methods=['GET'])
def home():

    return jsonify({
        "status": "success",
        "message": "Herbal Garden Translation API is running"
    })


if __name__ == '__main__':

    # Render provides PORT as an environment variable.
    port = int(os.environ.get('PORT', 9000))

    # IMPORTANT:
    # debug=False prevents Flask development reloader
    # from creating an extra process.
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False
    )