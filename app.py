# =========================================================
# IMPORTANT:
# Set Argos Translate sentence boundary detection BEFORE
# importing argostranslate.
#
# This prevents Argos from trying to use Stanza resources
# from GitHub during translation.
# =========================================================

import os

os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"


from flask import Flask, jsonify, request
from flask_cors import CORS

import argostranslate.package
import argostranslate.translate


# =========================================================
# Flask App
# =========================================================

app = Flask(__name__)

# Enable CORS
CORS(app)


# =========================================================
# Install / Load Translation Package
# =========================================================

def setup_translation(from_code="en", to_code="bn"):

    print("=" * 50)
    print(f"Setting up translation: {from_code} -> {to_code}")
    print("=" * 50)

    # -----------------------------------------------------
    # Clear cached language information
    # -----------------------------------------------------

    argostranslate.translate.get_installed_languages.cache_clear()

    # -----------------------------------------------------
    # Check installed translation packages
    # -----------------------------------------------------

    installed_packages = (
        argostranslate.package.get_installed_packages()
    )

    package_exists = any(
        pkg.type == "translate"
        and pkg.from_code == from_code
        and pkg.to_code == to_code
        for pkg in installed_packages
    )

    # -----------------------------------------------------
    # Install package if not already installed
    # -----------------------------------------------------

    if not package_exists:

        print(
            f"Translation package not found."
        )

        print(
            f"Installing {from_code} -> {to_code}"
        )

        # Update Argos package index
        argostranslate.package.update_package_index()

        # Get available packages
        available_packages = (
            argostranslate.package.get_available_packages()
        )

        # Find requested language pair
        matching_packages = [
            pkg
            for pkg in available_packages
            if pkg.from_code == from_code
            and pkg.to_code == to_code
        ]

        if not matching_packages:

            raise Exception(
                f"No Argos translation package available "
                f"for {from_code} -> {to_code}"
            )

        package_to_install = matching_packages[0]

        print(
            f"Downloading: "
            f"{package_to_install.from_name} -> "
            f"{package_to_install.to_name}"
        )

        # Download package
        download_path = package_to_install.download()

        print(
            "Installing downloaded translation package..."
        )

        # Install package
        argostranslate.package.install_from_path(
            download_path
        )

        print(
            "Translation package installed successfully."
        )

    else:

        print(
            f"Translation package already installed: "
            f"{from_code} -> {to_code}"
        )

    # -----------------------------------------------------
    # Clear language cache again after installation
    # -----------------------------------------------------

    argostranslate.translate.get_installed_languages.cache_clear()

    # -----------------------------------------------------
    # Load installed languages
    # -----------------------------------------------------

    installed_languages = (
        argostranslate.translate.get_installed_languages()
    )

    print(
        "Installed languages:",
        [
            language.code
            for language in installed_languages
        ]
    )

    # -----------------------------------------------------
    # Find source language
    # -----------------------------------------------------

    from_lang = next(
        (
            language
            for language in installed_languages
            if language.code == from_code
        ),
        None
    )

    # -----------------------------------------------------
    # Find target language
    # -----------------------------------------------------

    to_lang = next(
        (
            language
            for language in installed_languages
            if language.code == to_code
        ),
        None
    )

    # -----------------------------------------------------
    # Validate source language
    # -----------------------------------------------------

    if from_lang is None:

        raise Exception(
            f"Source language '{from_code}' "
            f"is not installed."
        )

    # -----------------------------------------------------
    # Validate target language
    # -----------------------------------------------------

    if to_lang is None:

        raise Exception(
            f"Target language '{to_code}' "
            f"is not installed."
        )

    # -----------------------------------------------------
    # Get translation object
    # -----------------------------------------------------

    translation = from_lang.get_translation(
        to_lang
    )

    # -----------------------------------------------------
    # Validate translation object
    # -----------------------------------------------------

    if translation is None:

        raise Exception(
            f"No direct translation route found "
            f"for {from_code} -> {to_code}"
        )

    print(
        f"Translation ready: "
        f"{from_code} -> {to_code}"
    )

    print(
        "Argos chunk type:",
        os.environ.get(
            "ARGOS_CHUNK_TYPE"
        )
    )

    return translation


# =========================================================
# Translate Individual Fields
# =========================================================

def translate_field(field, translation):

    # -----------------------------------------------------
    # String
    # -----------------------------------------------------

    if isinstance(field, str):

        return translation.translate(field)

    # -----------------------------------------------------
    # List
    # -----------------------------------------------------

    elif isinstance(field, list):

        translated_list = []

        for item in field:

            if isinstance(item, str):

                translated_list.append(
                    translation.translate(item)
                )

            else:

                translated_list.append(item)

        return translated_list

    # -----------------------------------------------------
    # Dictionary
    # -----------------------------------------------------

    elif isinstance(field, dict):

        translated_dict = {}

        for key, value in field.items():

            translated_dict[key] = translate_field(
                value,
                translation
            )

        return translated_dict

    # -----------------------------------------------------
    # Other data types
    # -----------------------------------------------------

    return field


# =========================================================
# Translation API
# =========================================================

@app.route(
    '/translate',
    methods=['POST']
)
def translate_text():

    try:

        # -------------------------------------------------
        # Read JSON body
        # -------------------------------------------------

        data = request.get_json(
            silent=True
        )

        if not data:

            return jsonify({
                "error":
                    "Request body is empty "
                    "or invalid JSON"
            }), 400

        # -------------------------------------------------
        # Get request data
        # -------------------------------------------------

        plant_details = data.get(
            "plantDetails"
        )

        from_code = data.get(
            "from_code"
        )

        to_code = data.get(
            "to_code"
        )

        # -------------------------------------------------
        # Validate plant details
        # -------------------------------------------------

        if plant_details is None:

            return jsonify({
                "error":
                    "Missing 'plantDetails'"
            }), 400

        # -------------------------------------------------
        # Validate source language
        # -------------------------------------------------

        if not from_code:

            return jsonify({
                "error":
                    "Missing 'from_code'"
            }), 400

        # -------------------------------------------------
        # Validate target language
        # -------------------------------------------------

        if not to_code:

            return jsonify({
                "error":
                    "Missing 'to_code'"
            }), 400

        # -------------------------------------------------
        # Log request
        # -------------------------------------------------

        print("=" * 50)

        print(
            f"Translation request received: "
            f"{from_code} -> {to_code}"
        )

        print(
            "ARGOS_CHUNK_TYPE:",
            os.environ.get(
                "ARGOS_CHUNK_TYPE"
            )
        )

        print("=" * 50)

        # -------------------------------------------------
        # Get translation object
        # -------------------------------------------------

        translation = setup_translation(
            from_code,
            to_code
        )

        # -------------------------------------------------
        # Fields that should be translated
        # -------------------------------------------------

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

        # -------------------------------------------------
        # Translate fields
        # -------------------------------------------------

        translated_details = {}

        for field in fields_to_translate:

            if field in plant_details:

                print(
                    f"Translating field: {field}"
                )

                translated_details[field] = (
                    translate_field(
                        plant_details[field],
                        translation
                    )
                )

            else:

                translated_details[field] = None

        # -------------------------------------------------
        # Successful response
        # -------------------------------------------------

        print(
            "Translation completed successfully."
        )

        return jsonify({

            "translatedDetails":
                translated_details,

            "source_language":
                from_code,

            "target_language":
                to_code

        }), 200

    # -----------------------------------------------------
    # Error handling
    # -----------------------------------------------------

    except Exception as e:

        print("=" * 60)

        print(
            "TRANSLATION ERROR:"
        )

        print(
            repr(e)
        )

        print("=" * 60)

        return jsonify({

            "error":
                str(e)

        }), 500


# =========================================================
# Health Check
# =========================================================

@app.route(
    '/',
    methods=['GET']
)
def home():

    return jsonify({

        "status":
            "success",

        "message":
            "Herbal Garden Translation API is running",

        "translation_engine":
            "Argos Translate",

        "chunk_type":
            os.environ.get(
                "ARGOS_CHUNK_TYPE"
            )

    })


# =========================================================
# Start Server
# =========================================================

if __name__ == '__main__':

    # Render provides PORT
    port = int(
        os.environ.get(
            'PORT',
            9000
        )
    )

    print("=" * 60)

    print(
        "Herbal Garden Translation Backend"
    )

    print(
        f"Port: {port}"
    )

    print(
        "Argos Chunk Type:",
        os.environ.get(
            "ARGOS_CHUNK_TYPE"
        )
    )

    print("=" * 60)

    app.run(
        host='0.0.0.0',
        port=port,
        debug=False
    )