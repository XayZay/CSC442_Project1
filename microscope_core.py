import datetime
import os
import sqlite3
import textwrap

SCOPE_CATEGORIES = {
    "Stereo Microscope": 20.0,
    "Light Microscope": 40.0,
    "Digital Microscope": 100.0,
    "Compound Microscope": 400.0,
    "Electron Microscope": 1000.0,
}

MEASUREMENT_CONVERSIONS = {
    "nm": 1e6,
    "µm": 1e3,
    "mm": 1.0,
    "cm": 0.1,
    "m": 0.001,
}

DATABASE_FILEPATH = os.path.join(os.path.dirname(__file__), "calculations.db")


def compute_actual_dimension(observed_mm, zoom_factor, target_unit):
    actual_mm = observed_mm / zoom_factor
    final_value = actual_mm * MEASUREMENT_CONVERSIONS[target_unit]
    step_by_step = textwrap.dedent(
        f"""
        Real Size = Measured Size ÷ Magnification
                  = {observed_mm:.6g} mm ÷ {zoom_factor:.6g}
                  = {actual_mm:.6g} mm
                  = {final_value:.6g} {target_unit}
        """
    ).strip()
    return actual_mm, final_value, step_by_step


def setup_database(db_path=DATABASE_FILEPATH):
    folder = os.path.dirname(db_path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder)

    with sqlite3.connect(db_path) as connection:
        db_cursor = connection.cursor()
        db_cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                microscope_type TEXT NOT NULL,
                magnification REAL NOT NULL,
                measured_size_mm REAL NOT NULL,
                output_unit TEXT NOT NULL,
                output_size REAL NOT NULL,
                image_filename TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def save_entry(
    user_name,
    scope_type,
    zoom_level,
    observed_size_mm,
    chosen_unit,
    computed_size,
    image_file,
    db_path=DATABASE_FILEPATH,
):
    setup_database(db_path)
    timestamp = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")
    with sqlite3.connect(db_path) as connection:
        db_cursor = connection.cursor()
        db_cursor.execute(
            """
            INSERT INTO calculations (
                username,
                microscope_type,
                magnification,
                measured_size_mm,
                output_unit,
                output_size,
                image_filename,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_name,
                scope_type,
                zoom_level,
                observed_size_mm,
                chosen_unit,
                computed_size,
                image_file,
                timestamp,
            ),
        )
        connection.commit()
        return db_cursor.lastrowid


def retrieve_entries(db_path=DATABASE_FILEPATH):
    setup_database(db_path)
    with sqlite3.connect(db_path) as connection:
        db_cursor = connection.cursor()
        db_cursor.execute(
            "SELECT id, username, microscope_type, magnification, measured_size_mm, output_unit, output_size, image_filename, created_at FROM calculations ORDER BY id DESC"
        )
        return db_cursor.fetchall()


def remove_entry(entry_id, db_path=DATABASE_FILEPATH):
    setup_database(db_path)
    with sqlite3.connect(db_path) as connection:
        db_cursor = connection.cursor()
        db_cursor.execute("DELETE FROM calculations WHERE id = ?", (entry_id,))
        connection.commit()
