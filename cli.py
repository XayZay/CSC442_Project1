import os
import pathlib
import sys

from microscope_core import (
    SCOPE_CATEGORIES,
    MEASUREMENT_CONVERSIONS,
    compute_actual_dimension,
    remove_entry,
    retrieve_entries,
    setup_database,
    save_entry,
)


def wipe_terminal():
    os.system("cls" if os.name == "nt" else "clear")


def pick_option(choices, prompt_text):
    print(prompt_text)
    for idx, item in enumerate(choices, start=1):
        print(f"  {idx}. {item}")

    while True:
        selection = input("Select an option: ").strip()
        if selection.isdigit():
            position = int(selection)
            if 1 <= position <= len(choices):
                return choices[position - 1]
        print("Invalid selection. Please choose a number from the list.")


def request_positive_number(prompt_text):
    while True:
        raw = input(prompt_text).strip()
        try:
            number = float(raw)
            if number <= 0:
                raise ValueError
            return number
        except ValueError:
            print("Please enter a positive numeric value.")


def request_image_filepath():
    while True:
        raw_path = input("Enter the specimen image file path: ").strip()
        if not raw_path:
            print("Image path is required.")
            continue
        resolved = pathlib.Path(raw_path)
        if resolved.is_file():
            return str(resolved.resolve())
        print("File not found. Enter a valid image path.")


def display_saved_entries():
    entries = retrieve_entries()
    if not entries:
        print("No saved calculation records found.")
        return

    print("\nSaved Calculations")
    print("ID | Username | Microscope | Measured (mm) | Output | Value | Image | Created")
    print("---|----------|------------|---------------|--------|-------|-------|--------")
    for row in entries:
        print(
            f"{row[0]} | {row[1]} | {row[2]} | {row[4]:.6g} | {row[5]} | {row[6]:.6g} | {row[7] or '-'} | {row[8]}"
        )


def erase_entry():
    entries = retrieve_entries()
    if not entries:
        print("No records available to delete.")
        return
    display_saved_entries()
    target_id = request_positive_number("Enter the ID of the record to delete: ")
    remove_entry(int(target_id))
    print("Record deleted.")


def run_calculation():
    user_name = input("Enter your username: ").strip()
    if not user_name:
        print("Username is required.")
        return

    img_path = request_image_filepath()
    observed_mm = request_positive_number("Enter the specimen size seen through the microscope (mm): ")
    scope_name = pick_option(list(SCOPE_CATEGORIES.keys()), "Choose a microscope type:")
    chosen_unit = pick_option(list(MEASUREMENT_CONVERSIONS.keys()), "Choose an output unit:")

    zoom_factor = SCOPE_CATEGORIES[scope_name]
    actual_mm, final_value, step_by_step = compute_actual_dimension(observed_mm, zoom_factor, chosen_unit)

    print("\nCalculation Result")
    print("------------------")
    print(step_by_step)
    print("\nSaving calculation to the database...")
    save_entry(
        user_name=user_name,
        scope_type=scope_name,
        zoom_level=zoom_factor,
        observed_size_mm=observed_mm,
        chosen_unit=chosen_unit,
        computed_size=final_value,
        image_file=img_path,
    )
    print("Saved.")


def entry_point():
    setup_database()
    while True:
        print("\nMicroscope Specimen Size Calculator")
        print("1) Perform a calculation")
        print("2) View saved records")
        print("3) Delete a saved record")
        print("4) Exit")
        action = input("Choose an action: ").strip()

        if action == "1":
            run_calculation()
        elif action == "2":
            display_saved_entries()
        elif action == "3":
            erase_entry()
        elif action == "4":
            print("Goodbye.")
            sys.exit(0)
        else:
            print("Invalid choice. Please select 1, 2, 3, or 4.")


if __name__ == "__main__":
    entry_point()
