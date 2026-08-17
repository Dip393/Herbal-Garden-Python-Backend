"""
One-time setup script for pythonBackend.

app.py uses Argos Translate to convert plant details between English,
Bengali and Hindi (see the language dropdown in plant-details.component.html).
Argos Translate does NOT ship with any language models built in -- 'pip install
argostranslate' only installs the library. The actual translation models
(en->bn, en->hi) have to be downloaded and installed separately, once, before
app.py's /translate endpoint will work.

Run this once, after `pip install -r requirements.txt`:

    python setup_translation_packages.py

It only needs to be run again if you set up the project on a new machine.
"""

import argostranslate.package

LANGUAGE_PAIRS = [
    ("en", "bn"),  # English -> Bengali
    ("en", "hi"),  # English -> Hindi
]


def main():
    print("Updating Argos Translate package index...")
    argostranslate.package.update_package_index()
    available_packages = argostranslate.package.get_available_packages()

    for from_code, to_code in LANGUAGE_PAIRS:
        match = next(
            (
                p
                for p in available_packages
                if p.from_code == from_code and p.to_code == to_code
            ),
            None,
        )
        if match is None:
            print(f"  ! No package found for {from_code} -> {to_code}, skipping.")
            continue

        print(f"  Downloading & installing {match}...")
        argostranslate.package.install_from_path(match.download())

    print("Done. Installed language packages:")
    for pkg in argostranslate.package.get_installed_packages():
        print(f"  - {pkg}")


if __name__ == "__main__":
    main()
