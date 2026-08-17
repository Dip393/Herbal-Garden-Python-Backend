from flask import Flask, jsonify, request
from flask_cors import CORS
import argostranslate.package
import argostranslate.translate
import os

app = Flask(__name__)
CORS(app)


# ---------------------------------------------------------
# Install required translation packages
# ---------------------------------------------------------
def install_translation_package(from_code, to_code):
    """
    Make sure the requested Argos translation package
    is installed.
    """

    # First check whether translation is already installed
    installed_languages = argostranslate.translate.get_installed_languages()

    from_lang = next(
        (lang for lang in installed_languages if lang.code == from_code),
        None
    )

    to_lang = next(
        (lang for lang in installed_languages if lang.code == to_code),
        None
    )

    if from_lang and to_lang:
        translation = from_lang.get_translation(to_lang)

        if translation is not None:
            return translation

    # Update package index
    print(f"Updating Argos package index for {from_code} -> {to_code}...")

    argostranslate.package.update_package_index()

    # Get available packages
    available_packages = argostranslate.package.get_available_packages()

    # Find required package
    matching_packages = [
        pkg
        for pkg in available_packages
        if pkg.from_code == from_code
        and pkg.to_code == to_code
    ]

    if not matching_packages:
        raise Exception(
            f"No Argos translation package available for "
            f"{from_code} -> {to_code}"
        )

    package_to_install = matching_packages[0]

    print(
        f"Installing translation package: "
        f"{package_to_install.from_name} -> "
        f"{package_to_install.to_name}"
    )

    # Download package
    download_path = package_to_install.download()

    # Install package
    argostranslate.package.install_from_path(download_path)

    # Clear Argos language cache
    argostranslate.translate.get_installed_languages.cache_clear()

    # Load languages again
    installed_languages = argostranslate.translate.get_installed_languages()

    from_lang = next(
        (lang for lang in installed_languages if lang.code == from_code),
        None
    )

    to_lang = next(
        (lang for lang in installed_languages if lang.code == to_code),
        None
    )

    if not from_lang:
        raise Exception(
            f"Source language '{from_code}' was not loaded."
        )

    if not to_lang:
        raise Exception(
            f"Target language '{to_code}' was not loaded."
        )

    translation = from_lang.get_translation(to_lang)

    if translation is None:
        raise Exception(
            f"Translation object could not be created for "
            f"{from_code} -> {to_code}"
        )

    print(
        f"Translation ready: "
        f"{from_code} -> {to_code}"
    )

    return translation


# ---------------------------------------------------------
# Translate helper
# ---------------------------------------------------------
def translate_field(field, translation):

    if isinstance(field, str):
        return translation.translate(field)

    elif isinstance(field, list):
        return [
            translation.translate(item)
            if isinstance(item, str)
            else item
            for item in field
        ]

    elif isinstance(field, dict):
        return {
            key: translate_field(value, translation)
            for key, value in field.items()
        }

    return field


# ---------------------------------------------------------
# Translation API
# ---------------------------------------------------------
@app.route('/translate', methods=['POST'])
def translate_text():

    try:

        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "error": "Request body is empty or invalid JSON"
            }), 400

        if 'plantDetails' not in data:
            return jsonify({
                "error": "Missing 'plantDetails' in request body"
            }), 400

        if 'from_code' not in data:
            return jsonify({
                "error": "Missing 'from_code' in request body"
            }), 400

        if 'to_code' not in data:
            return jsonify({
                "error": "Missing 'to_code' in request body"
            }), 400

        plant_details = data['plantDetails']

        from_code = data['from_code']
        to_code = data['to_code']

        print(
            f"Translation request: "
            f"{from_code} -> {to_code}"
        )

        # Get translation object
        translation = install_translation_package(
            from_code,
            to_code
        )

        # Fields that need translation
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

        for field in fields_to_translate:

            if field in plant_details:

                translated_details[field] = translate_field(
                    plant_details[field],
                    translation
                )

            else:

                translated_details[field] = plant_details.get(field)

        return jsonify({
            "translatedDetails": translated_details,
            "source_language": from_code,
            "target_language": to_code
        }), 200

    except Exception as e:

        print("Translation error:", str(e))

        return jsonify({
            "error": str(e)
        }), 500


# ---------------------------------------------------------
# Health check
# ---------------------------------------------------------
@app.route('/', methods=['GET'])
def home():

    return jsonify({
        "status": "success",
        "message": "Herbal Garden Translation API is running"
    })


# ---------------------------------------------------------
# Start server
# ---------------------------------------------------------
if __name__ == '__main__':

    port = int(os.environ.get('PORT', 9000))

    app.run(
        host='0.0.0.0',
        port=port,
        debug=False
    )