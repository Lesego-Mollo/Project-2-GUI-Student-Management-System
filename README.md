# GUI Student Management System (Tkinter)

Small desktop app to manage student records using Python Tkinter and SQLite.

Features
- Add student (name, age, grade) with input validation
- Display all students in a table
- Search by name or grade
- Save/load from an SQLite database (`students.db`)
- Export student list to CSV (Excel-friendly)

How to run
1. Make sure you have Python 3.8+ installed.
2. (Optional) Create and activate a virtual environment.
3. From the project folder, run:

```pwsh
python main.py
```

Files
- `main.py` - Tkinter-based GUI application
- `student_db.py` - SQLite helper (create table, add, list, search, export CSV)
- `students.db` - created automatically when the app runs
- `requirements.txt` - empty (only stdlib is used). Add `openpyxl` if you want native xlsx export.

Stretch ideas
- Export to native Excel `.xlsx` using `openpyxl` or `pandas`
- Edit / delete records from the table
- Pagination and sorting
- Add more fields (email, ID number, photo)

Notes
- Export uses CSV for maximum portability and to avoid extra dependencies.
- The DB file is stored in the same folder as the app by default.
