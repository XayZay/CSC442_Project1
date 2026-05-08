import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from microscope_core import (
    SCOPE_CATEGORIES,
    MEASUREMENT_CONVERSIONS,
    compute_actual_dimension,
    remove_entry,
    retrieve_entries,
    setup_database,
    save_entry,
)


class SpecimenSizeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Microscope Specimen Size Calculator")
        self.geometry("820x670")
        self.resizable(False, False)

        setup_database()
        self.specimen_image_path = None
        self.loaded_photo = None

        self._build_interface()
        self._reload_history_table()

    def _build_interface(self):
        wrapper = ttk.Frame(self, padding=16)
        wrapper.pack(fill=tk.BOTH, expand=True)

        panel_left = ttk.Frame(wrapper)
        panel_left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        panel_right = ttk.Frame(wrapper)
        panel_right.grid(row=0, column=1, sticky="nsew")

        lbl_user = ttk.Label(panel_left, text="Username:")
        lbl_user.grid(row=0, column=0, sticky="w")
        self.txt_user = ttk.Entry(panel_left, width=34)
        self.txt_user.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        btn_upload = ttk.Button(panel_left, text="Upload specimen image", command=self._pick_image)
        btn_upload.grid(row=2, column=0, sticky="ew")

        self.lbl_filename = ttk.Label(panel_left, text="No image selected")
        self.lbl_filename.grid(row=3, column=0, sticky="w", pady=(8, 12))

        self.img_canvas = tk.Canvas(panel_left, width=320, height=240, bg="#f4f4f4", bd=1, relief=tk.SOLID)
        self.img_canvas.grid(row=4, column=0, pady=(0, 20))

        lbl_scope = ttk.Label(panel_left, text="Microscope type:")
        lbl_scope.grid(row=5, column=0, sticky="w")
        self.cmb_scope = ttk.Combobox(panel_left, values=list(SCOPE_CATEGORIES.keys()), state="readonly")
        self.cmb_scope.grid(row=6, column=0, sticky="ew", pady=(0, 10))
        self.cmb_scope.current(0)

        lbl_unit = ttk.Label(panel_left, text="Output unit:")
        lbl_unit.grid(row=7, column=0, sticky="w")
        self.cmb_unit = ttk.Combobox(panel_left, values=list(MEASUREMENT_CONVERSIONS.keys()), state="readonly")
        self.cmb_unit.grid(row=8, column=0, sticky="ew", pady=(0, 10))
        self.cmb_unit.current(2)

        lbl_dimension = ttk.Label(panel_left, text="Measured specimen size (mm):")
        lbl_dimension.grid(row=9, column=0, sticky="w")
        self.txt_dimension = ttk.Entry(panel_left, width=34)
        self.txt_dimension.grid(row=10, column=0, sticky="ew", pady=(0, 20))

        btn_compute = ttk.Button(panel_left, text="Calculate real size", command=self._run_computation)
        btn_compute.grid(row=11, column=0, sticky="ew")

        self.output_box = tk.Text(panel_left, width=42, height=8, wrap=tk.WORD, state="disabled")
        self.output_box.grid(row=12, column=0, pady=(16, 0))

        lbl_history = ttk.Label(panel_right, text="Calculation History")
        lbl_history.pack(anchor="w")

        self.tbl_history = ttk.Treeview(
            panel_right,
            columns=("username", "microscope", "size", "unit", "result", "created"),
            show="headings",
            height=20,
        )
        self.tbl_history.heading("username", text="Username")
        self.tbl_history.heading("microscope", text="Microscope")
        self.tbl_history.heading("size", text="Measured (mm)")
        self.tbl_history.heading("unit", text="Output")
        self.tbl_history.heading("result", text="Result")
        self.tbl_history.heading("created", text="Created")
        self.tbl_history.column("username", width=100)
        self.tbl_history.column("microscope", width=120)
        self.tbl_history.column("size", width=90)
        self.tbl_history.column("unit", width=60)
        self.tbl_history.column("result", width=120)
        self.tbl_history.column("created", width=140)
        self.tbl_history.pack(fill=tk.BOTH, expand=True)

        btn_remove = ttk.Button(panel_right, text="Delete selected record", command=self._erase_selected)
        btn_remove.pack(fill=tk.X, pady=(10, 0))

    def _pick_image(self):
        filepath = filedialog.askopenfilename(
            title="Select specimen image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All files", "*")],
        )
        if filepath:
            self.specimen_image_path = filepath
            self.lbl_filename.config(text=os.path.basename(filepath))
            self._render_thumbnail(filepath)

    def _render_thumbnail(self, filepath):
        try:
            pic = Image.open(filepath)
            pic.thumbnail((320, 240), Image.LANCZOS)
            self.loaded_photo = ImageTk.PhotoImage(pic)
            self.img_canvas.delete("all")
            self.img_canvas.create_image(160, 120, image=self.loaded_photo)
        except Exception as err:
            messagebox.showerror("Image preview error", f"Unable to open image:\n{err}")

    def _run_computation(self):
        user_name = self.txt_user.get().strip()
        if not user_name:
            messagebox.showwarning("Missing username", "Please enter your username.")
            return

        if not self.specimen_image_path:
            messagebox.showwarning("Missing image", "Please upload a specimen image.")
            return

        raw_input = self.txt_dimension.get().strip()
        try:
            observed_mm = float(raw_input)
            if observed_mm <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid input", "Please enter a positive numeric size in millimeters.")
            return

        scope_name = self.cmb_scope.get()
        chosen_unit = self.cmb_unit.get()
        zoom_factor = SCOPE_CATEGORIES[scope_name]

        _, final_value, step_by_step = compute_actual_dimension(observed_mm, zoom_factor, chosen_unit)
        display_text = f"Result: {final_value:.6g} {chosen_unit}\n\n{step_by_step}"
        self.output_box.config(state="normal")
        self.output_box.delete("1.0", tk.END)
        self.output_box.insert(tk.END, display_text)
        self.output_box.config(state="disabled")

        save_entry(
            user_name=user_name,
            scope_type=scope_name,
            zoom_level=zoom_factor,
            observed_size_mm=observed_mm,
            chosen_unit=chosen_unit,
            computed_size=final_value,
            image_file=self.specimen_image_path,
        )
        self._reload_history_table()

    def _reload_history_table(self):
        for child in self.tbl_history.get_children():
            self.tbl_history.delete(child)
        for row in retrieve_entries():
            self.tbl_history.insert(
                "",
                tk.END,
                iid=row[0],
                values=(
                    row[1],
                    row[2],
                    f"{row[4]:.6g}",
                    row[5],
                    f"{row[6]:.6g}",
                    row[8],
                ),
            )

    def _erase_selected(self):
        chosen = self.tbl_history.selection()
        if not chosen:
            messagebox.showinfo("No selection", "Select a record in the history table first.")
            return
        entry_id = int(chosen[0])
        if messagebox.askyesno("Delete record", "Delete the selected calculation record?"):
            remove_entry(entry_id)
            self._reload_history_table()


if __name__ == "__main__":
    application = SpecimenSizeApp()
    application.mainloop()
