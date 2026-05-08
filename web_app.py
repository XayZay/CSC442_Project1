import os
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

from microscope_core import (
    SCOPE_CATEGORIES,
    MEASUREMENT_CONVERSIONS,
    compute_actual_dimension,
    remove_entry,
    retrieve_entries,
    setup_database,
    save_entry,
)

ROOT_DIR = Path(__file__).resolve().parent
UPLOAD_DIRECTORY = ROOT_DIR / "uploads"
PERMITTED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "bmp"}

web_server = Flask(__name__)
web_server.secret_key = "a-very-secret-key-for-local-development"
web_server.config["UPLOAD_FOLDER"] = UPLOAD_DIRECTORY
web_server.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

UPLOAD_DIRECTORY.mkdir(exist_ok=True)
setup_database()


def is_valid_extension(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in PERMITTED_EXTENSIONS


@web_server.route("/uploads/<filename>")
def serve_upload(filename):
    return send_from_directory(web_server.config["UPLOAD_FOLDER"], filename)


@web_server.route("/", methods=["GET", "POST"])
def home_page():
    outcome = None
    step_by_step = None
    attached_file = None

    if request.method == "POST":
        user_name = request.form.get("username", "").strip()
        scope_name = request.form.get("microscope_type")
        chosen_unit = request.form.get("output_unit")
        raw_dimension = request.form.get("measured_size_mm", "").strip()
        uploaded_image = request.files.get("specimen_image")

        if not user_name:
            flash("Please enter your username.", "warning")
        elif not raw_dimension:
            flash("Please enter the measured specimen size.", "warning")
        elif not scope_name or scope_name not in SCOPE_CATEGORIES:
            flash("Please choose a valid microscope type.", "warning")
        elif not chosen_unit or chosen_unit not in MEASUREMENT_CONVERSIONS:
            flash("Please choose a valid output unit.", "warning")
        elif not uploaded_image or uploaded_image.filename == "":
            flash("Please upload a specimen image.", "warning")
        elif not is_valid_extension(uploaded_image.filename):
            flash("Allowed image formats are PNG, JPG, JPEG, GIF, BMP.", "warning")
        else:
            try:
                observed_mm = float(raw_dimension)
                if observed_mm <= 0:
                    raise ValueError
            except ValueError:
                flash("Measured size must be a positive number.", "warning")
            else:
                safe_name = secure_filename(uploaded_image.filename)
                stored_path = web_server.config["UPLOAD_FOLDER"] / f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{safe_name}"
                uploaded_image.save(stored_path)
                attached_file = stored_path.name

                zoom_factor = SCOPE_CATEGORIES[scope_name]
                _, final_value, step_by_step = compute_actual_dimension(observed_mm, zoom_factor, chosen_unit)
                outcome = f"{final_value:.6g} {chosen_unit}"

                save_entry(
                    user_name=user_name,
                    scope_type=scope_name,
                    zoom_level=zoom_factor,
                    observed_size_mm=observed_mm,
                    chosen_unit=chosen_unit,
                    computed_size=final_value,
                    image_file=str(stored_path.name),
                )
                flash("Calculation saved successfully.", "success")

    return render_template(
        "index.html",
        microscope_types=SCOPE_CATEGORIES,
        output_units=MEASUREMENT_CONVERSIONS.keys(),
        result=outcome,
        breakdown=step_by_step,
        selected_file=attached_file,
    )


@web_server.route("/history")
def history_page():
    entries = retrieve_entries()
    return render_template("history.html", records=entries)


@web_server.route("/delete/<int:record_id>", methods=["POST"])
def delete_entry(record_id):
    remove_entry(record_id)
    flash("Record deleted.", "info")
    return redirect(url_for("history_page"))


if __name__ == "__main__":
    web_server.run(debug=True)
