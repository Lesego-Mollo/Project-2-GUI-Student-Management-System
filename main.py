import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from student_db import StudentDB

DB = StudentDB()

class StudentApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System")
        self.geometry("700x500")
        self.resizable(True, True)

        # editing state (None when not editing)
        self.editing_id = None

        self._build_ui()
        self._load_table()

    def _build_ui(self):
        frm = ttk.Frame(self)
        frm.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Form
        form = ttk.LabelFrame(frm, text="Add Student")
        form.pack(fill=tk.X, padx=4, pady=4)

        ttk.Label(form, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=4, pady=4)
        self.name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var, width=30).grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(form, text="Age:").grid(row=0, column=2, sticky=tk.W, padx=4, pady=4)
        self.age_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.age_var, width=10).grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(form, text="Grade:").grid(row=0, column=4, sticky=tk.W, padx=4, pady=4)
        self.grade_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.grade_var, width=10).grid(row=0, column=5, padx=4, pady=4)

        # Add / Update / Cancel buttons
        self.add_btn = ttk.Button(form, text="Add", command=self.add_student)
        self.add_btn.grid(row=0, column=6, padx=6)

        self.update_btn = ttk.Button(form, text="Update", command=self.update_student)
        self.update_btn.grid(row=0, column=7, padx=6)
        self.update_btn.config(state=tk.DISABLED)

        self.cancel_btn = ttk.Button(form, text="Cancel", command=self.cancel_edit)
        self.cancel_btn.grid(row=0, column=8, padx=6)
        self.cancel_btn.config(state=tk.DISABLED)

        # Search and export
        toolfrm = ttk.Frame(frm)
        toolfrm.pack(fill=tk.X, padx=4, pady=6)
        ttk.Label(toolfrm, text="Search:").pack(side=tk.LEFT, padx=(0,4))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolfrm, textvariable=self.search_var)
        search_entry.pack(side=tk.LEFT, padx=(0,8))
        search_entry.bind("<Return>", lambda e: self.search())
        ttk.Button(toolfrm, text="Search", command=self.search).pack(side=tk.LEFT)
        ttk.Button(toolfrm, text="Show All", command=self._load_table).pack(side=tk.LEFT, padx=6)
        ttk.Button(toolfrm, text="Export CSV", command=self.export_csv).pack(side=tk.RIGHT, padx=(6,0))
        ttk.Button(toolfrm, text="Export Excel", command=self.export_xlsx).pack(side=tk.RIGHT)

        # Table
        self.tree = ttk.Treeview(frm, columns=("id","name","age","grade"), show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("age", text="Age")
        self.tree.heading("grade", text="Grade")
        self.tree.column("id", width=50, anchor=tk.CENTER)
        self.tree.column("name", width=300)
        self.tree.column("age", width=60, anchor=tk.CENTER)
        self.tree.column("grade", width=80, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(frm, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

    def validate_input(self, name: str, age: str, grade: str):
        name = name.strip()
        grade = grade.strip()
        if not name:
            return False, "Name is required"
        if not age:
            return False, "Age is required"
        try:
            age_i = int(age)
            if age_i <= 0:
                return False, "Age must be positive"
        except ValueError:
            return False, "Age must be an integer"
        if not grade:
            return False, "Grade is required"
        return True, ""

    def add_student(self):
        name = self.name_var.get()
        age = self.age_var.get()
        grade = self.grade_var.get()
        ok, msg = self.validate_input(name, age, grade)
        if not ok:
            messagebox.showwarning("Validation error", msg)
            return
        try:
            DB.add_student(name.strip(), int(age), grade.strip())
            messagebox.showinfo("Success", f"Added {name}")
            self.name_var.set("")
            self.age_var.set("")
            self.grade_var.set("")
            self._load_table()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _load_table(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        rows = DB.get_all()
        for r in rows:
            self.tree.insert("", tk.END, values=r)

    def search(self):
        q = self.search_var.get().strip()
        for r in self.tree.get_children():
            self.tree.delete(r)
        if not q:
            self._load_table()
            return
        rows = DB.search(q)
        for r in rows:
            self.tree.insert("", tk.END, values=r)

    # --- Edit / Delete helpers ---
    def start_edit(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select record", "Please select a record to edit")
            return
        vals = self.tree.item(sel[0])['values']
        self.editing_id = vals[0]
        self.name_var.set(vals[1])
        self.age_var.set(str(vals[2]))
        self.grade_var.set(vals[3])
        # switch buttons
        self.add_btn.config(state=tk.DISABLED)
        self.update_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.NORMAL)

    def update_student(self):
        if self.editing_id is None:
            messagebox.showwarning("No edit", "No record is being edited")
            return
        name = self.name_var.get()
        age = self.age_var.get()
        grade = self.grade_var.get()
        ok, msg = self.validate_input(name, age, grade)
        if not ok:
            messagebox.showwarning("Validation error", msg)
            return
        try:
            DB.update_student(self.editing_id, name.strip(), int(age), grade.strip())
            messagebox.showinfo("Updated", f"Updated {name}")
            self.cancel_edit()
            self._load_table()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def cancel_edit(self):
        self.editing_id = None
        self.name_var.set("")
        self.age_var.set("")
        self.grade_var.set("")
        self.add_btn.config(state=tk.NORMAL)
        self.update_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.DISABLED)

    def delete_student(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select record", "Please select a record to delete")
            return
        vals = self.tree.item(sel[0])['values']
        student_id = vals[0]
        name = vals[1]
        if not messagebox.askyesno("Confirm delete", f"Delete {name} (ID {student_id})?"):
            return
        try:
            DB.delete_student(student_id)
            messagebox.showinfo("Deleted", f"Deleted {name}")
            self._load_table()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*")],
            title="Export to CSV",
        )
        if not path:
            return
        try:
            DB.export_csv(path)
            messagebox.showinfo("Exported", f"Exported to {path}")
        except Exception as e:
            messagebox.showerror("Export error", str(e))

    def export_xlsx(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*")],
            title="Export to Excel (.xlsx)",
        )
        if not path:
            return
        try:
            DB.export_xlsx(path)
            messagebox.showinfo("Exported", f"Exported to {path}")
        except Exception as e:
            messagebox.showerror("Export error", str(e))


if __name__ == "__main__":
    app = StudentApp()
    app.mainloop()
