import sqlite3
from typing import List, Tuple
import csv

DB_PATH = "students.db"

class StudentDB:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self._ensure_table()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _ensure_table(self):
        conn = self._connect()
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                grade TEXT NOT NULL
            )
            """
        )
        conn.commit()
        conn.close()

    def add_student(self, name: str, age: int, grade: str) -> int:
        conn = self._connect()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO students (name, age, grade) VALUES (?, ?, ?)",
            (name, age, grade),
        )
        conn.commit()
        rowid = cur.lastrowid
        conn.close()
        return rowid

    def get_all(self) -> List[Tuple[int, str, int, str]]:
        conn = self._connect()
        cur = conn.cursor()
        cur.execute("SELECT id, name, age, grade FROM students ORDER BY id DESC")
        rows = cur.fetchall()
        conn.close()
        return rows

    def search(self, query: str) -> List[Tuple[int, str, int, str]]:
        q = f"%{query}%"
        conn = self._connect()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, name, age, grade FROM students WHERE name LIKE ? OR grade LIKE ? ORDER BY id DESC",
            (q, q),
        )
        rows = cur.fetchall()
        conn.close()
        return rows

    def export_csv(self, csv_path: str) -> None:
        rows = self.get_all()
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Age", "Grade"])
            for r in rows:
                writer.writerow(r)

    def export_xlsx(self, xlsx_path: str) -> None:
        """Export all students to an Excel .xlsx file using openpyxl."""
        try:
            from openpyxl import Workbook
        except Exception as e:
            raise RuntimeError("openpyxl is required to export XLSX. Install it or export CSV instead.") from e

        rows = self.get_all()
        wb = Workbook()
        ws = wb.active
        ws.title = "Students"
        ws.append(["ID", "Name", "Age", "Grade"])
        for r in rows:
            ws.append(list(r))
        wb.save(xlsx_path)

    def update_student(self, student_id: int, name: str, age: int, grade: str) -> None:
        """Update a student record by id."""
        conn = self._connect()
        cur = conn.cursor()
        cur.execute(
            "UPDATE students SET name = ?, age = ?, grade = ? WHERE id = ?",
            (name, age, grade, student_id),
        )
        conn.commit()
        conn.close()

    def delete_student(self, student_id: int) -> None:
        """Delete a student record by id."""
        conn = self._connect()
        cur = conn.cursor()
        cur.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        conn.close()


if __name__ == "__main__":
    # quick smoke test
    db = StudentDB()
    print('DB initialized at', db.path)
