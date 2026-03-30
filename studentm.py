import tkinter as tk
from tkinter import messagebox, ttk
from collections import deque
import mysql.connector



class StudentSystem:

    def __init__(self):
        # -------- DATABASE CONNECTION --------
        try:
            self.db = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="student management system"
            )
            self.cursor = self.db.cursor()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))
            exit()

        # -------- DATA STRUCTURES --------
        self.undo_stack = []
        self.registration_queue = deque()

        # -------- DECLARE ATTRIBUTES --------
        self.root = None
        self.entry_id = None
        self.entry_name = None
        self.entry_program = None
        self.entry_year = None
        self.table = None

        self.main_window()

    # ---------------- MAIN WINDOW ----------------
    def main_window(self):
        self.root = tk.Tk()
        self.root.title("Student Management System")
        self.root.geometry("750x550")
        self.root.configure(bg="#f0f4f7")

        # -------- TITLE --------
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        title_frame.pack(fill="x")

        tk.Label(
            title_frame,
            text="STUDENT MANAGEMENT SYSTEM",
            bg="#2c3e50",
            fg="white",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        # -------- FORM --------
        form = tk.Frame(self.root, bg="#f0f4f7")
        form.pack(pady=15)

        tk.Label(form, text="ID", bg="#f0f4f7").grid(row=0, column=0)
        self.entry_id = tk.Entry(form)
        self.entry_id.grid(row=0, column=1)

        tk.Label(form, text="Name", bg="#f0f4f7").grid(row=1, column=0)
        self.entry_name = tk.Entry(form)
        self.entry_name.grid(row=1, column=1)

        tk.Label(form, text="Program", bg="#f0f4f7").grid(row=2, column=0)
        self.entry_program = tk.Entry(form)
        self.entry_program.grid(row=2, column=1)

        tk.Label(form, text="Year", bg="#f0f4f7").grid(row=3, column=0)
        self.entry_year = tk.Entry(form)
        self.entry_year.grid(row=3, column=1)

        # -------- BUTTONS --------
        btn = tk.Frame(self.root, bg="#f0f4f7")
        btn.pack(pady=10)

        tk.Button(btn, text="Add", bg="#27ae60", fg="white", width=10, command=self.add_student).grid(row=0, column=0, padx=5)
        tk.Button(btn, text="Search", bg="#2980b9", fg="white", width=10, command=self.search_student).grid(row=0, column=1, padx=5)
        tk.Button(btn, text="Update", bg="#f39c12", fg="white", width=10, command=self.update_student).grid(row=0, column=2, padx=5)
        tk.Button(btn, text="Delete", bg="#c0392b", fg="white", width=10, command=self.delete_student).grid(row=0, column=3, padx=5)
        tk.Button(btn, text="Undo", bg="#8e44ad", fg="white", width=10, command=self.undo_delete).grid(row=0, column=4, padx=5)

        # -------- TABLE --------
        cols = ("ID", "Name", "Program", "Year")
        self.table = ttk.Treeview(self.root, columns=cols, show="headings")

        for c in cols:
            self.table.heading(c, text=c)
            self.table.column(c, anchor="center")

        self.table.pack(fill="both", expand=True, pady=15)

        # Load data from database
        self.display_students()

        self.root.mainloop()

    # ---------------- FUNCTIONS ----------------
    def clear_form(self):
        self.entry_id.delete(0, tk.END)
        self.entry_name.delete(0, tk.END)
        self.entry_program.delete(0, tk.END)
        self.entry_year.delete(0, tk.END)

    def add_student(self):
        sid = self.entry_id.get().strip()
        name = self.entry_name.get().strip()
        prog = self.entry_program.get().strip()
        year = self.entry_year.get().strip()

        if not (sid and name and prog and year):
            messagebox.showerror("Error", "Fill all fields")
            return

        try:
            sql = "INSERT INTO students (id, name, program, year) VALUES (%s, %s, %s, %s)"
            self.cursor.execute(sql, (sid, name, prog, year))
            self.db.commit()

            self.display_students()
            self.clear_form()

            messagebox.showinfo("Success", "Student Added")

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))

    def search_student(self):
        sid = self.entry_id.get().strip()

        try:
            self.cursor.execute("SELECT * FROM students WHERE id=%s", (sid,))
            result = self.cursor.fetchone()

            if result:
                messagebox.showinfo("Student", f"{result[1]}\n{result[2]}\nYear {result[3]}")
            else:
                messagebox.showerror("Error", "Not Found")

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))

    def update_student(self):
        sid = self.entry_id.get().strip()

        try:
            sql = "UPDATE students SET name=%s, program=%s, year=%s WHERE id=%s"
            self.cursor.execute(sql, (
                self.entry_name.get(),
                self.entry_program.get(),
                self.entry_year.get(),
                sid
            ))
            self.db.commit()

            if self.cursor.rowcount:
                self.display_students()
                messagebox.showinfo("Success", "Updated Successfully")
            else:
                messagebox.showerror("Error", "Not Found")

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))

    def delete_student(self):
        sid = self.entry_id.get().strip()

        try:
            self.cursor.execute("SELECT * FROM students WHERE id=%s", (sid,))
            data = self.cursor.fetchone()

            if data:
                self.undo_stack.append(data)

                self.cursor.execute("DELETE FROM students WHERE id=%s", (sid,))
                self.db.commit()

                self.display_students()
                messagebox.showinfo("Success", "Deleted Successfully")
            else:
                messagebox.showerror("Error", "Not Found")

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))

    def undo_delete(self):
        if not self.undo_stack:
            messagebox.showinfo("Info", "Nothing to undo")
            return

        s = self.undo_stack.pop()

        try:
            self.cursor.execute(
                "INSERT INTO students (id, name, program, year) VALUES (%s, %s, %s, %s)",
                s
            )
            self.db.commit()

            self.display_students()
            messagebox.showinfo("Success", "Undo Successful")

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))

    def display_students(self):
        for item in self.table.get_children():
            self.table.delete(item)

        try:
            self.cursor.execute("SELECT * FROM students")
            rows = self.cursor.fetchall()

            for row in rows:
                self.table.insert("", tk.END, values=row)

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", str(err))


# -------- RUN SYSTEM --------
StudentSystem()