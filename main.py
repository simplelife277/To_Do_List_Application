#Day 10 – To-Do List Application

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime


# ==============================
# APPLICATION CONFIGURATION
# ==============================

APP_TITLE = "TaskFlow - To-Do Manager"
FILE_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")

BG_COLOR = "#F4F5FB"
SIDEBAR_COLOR = "#201B3C"
PRIMARY_COLOR = "#7456E8"
WHITE = "#FFFFFF"
TEXT_COLOR = "#25233A"
MUTED_COLOR = "#85839A"
GREEN = "#16A36A"
RED = "#E05260"


# ==============================
# MAIN APPLICATION
# ==============================

class TodoApp:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1100x720")
        self.root.minsize(900, 600)
        self.root.configure(bg=BG_COLOR)

        self.tasks = self.load_tasks()

        self.setup_styles()
        self.create_interface()
        self.refresh_tasks()

    # ==============================
    # LOAD TASKS
    # ==============================

    def load_tasks(self):

        if os.path.exists(FILE_NAME):

            try:
                with open(FILE_NAME, "r", encoding="utf-8") as file:
                    data = json.load(file)

                if isinstance(data, list):
                    return data

            except (json.JSONDecodeError, OSError):
                messagebox.showwarning(
                    "File Warning",
                    "Could not read tasks.json. Starting with an empty task list."
                )

        return []

    # ==============================
    # SAVE TASKS
    # ==============================

    def save_tasks(self):

        try:
            with open(FILE_NAME, "w", encoding="utf-8") as file:
                json.dump(self.tasks, file, indent=4)

        except OSError as error:
            messagebox.showerror("Save Error", str(error))

    # ==============================
    # STYLES
    # ==============================

    def setup_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT_COLOR,
            rowheight=42,
            fieldbackground=WHITE,
            font=("Segoe UI", 10),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#EAE7F7",
            foreground=TEXT_COLOR,
            font=("Segoe UI", 10, "bold"),
            padding=12,
            borderwidth=0
        )

        style.map(
            "Treeview",
            background=[("selected", "#E7E0FF")],
            foreground=[("selected", TEXT_COLOR)]
        )

    # ==============================
    # CREATE INTERFACE
    # ==============================

    def create_interface(self):

        # Main container
        main_frame = tk.Frame(self.root, bg=BG_COLOR)
        main_frame.pack(fill="both", expand=True)

        # Sidebar
        sidebar = tk.Frame(
            main_frame,
            bg=SIDEBAR_COLOR,
            width=230
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="✦ TaskFlow",
            font=("Segoe UI", 23, "bold"),
            bg=SIDEBAR_COLOR,
            fg=WHITE
        ).pack(pady=(40, 8))

        tk.Label(
            sidebar,
            text="YOUR PERSONAL TASK MANAGER",
            font=("Segoe UI", 8, "bold"),
            bg=SIDEBAR_COLOR,
            fg="#A9A3C8"
        ).pack(pady=(0, 50))

        tk.Label(
            sidebar,
            text="WORKSPACE",
            font=("Segoe UI", 9, "bold"),
            bg=SIDEBAR_COLOR,
            fg="#A9A3C8"
        ).pack(anchor="w", padx=25, pady=(0, 15))

        self.sidebar_label(
            sidebar, "▣   All Tasks"
        )

        self.sidebar_label(
            sidebar, "✓   Completed"
        )

        self.sidebar_label(
            sidebar, "◷   Pending"
        )

        tk.Label(
            sidebar,
            text="PYTHON PROJECT\nDAY 10",
            font=("Segoe UI", 10, "bold"),
            bg=SIDEBAR_COLOR,
            fg="#A9A3C8",
            justify="left"
        ).pack(side="bottom", anchor="w", padx=25, pady=30)

        # Content area
        content = tk.Frame(main_frame, bg=BG_COLOR)
        content.pack(side="left", fill="both", expand=True, padx=35, pady=30)

        # Header
        header = tk.Frame(content, bg=BG_COLOR)
        header.pack(fill="x")

        tk.Label(
            header,
            text="My Tasks",
            font=("Segoe UI", 27, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Organize your day and get things done.",
            font=("Segoe UI", 11),
            bg=BG_COLOR,
            fg=MUTED_COLOR
        ).pack(anchor="w", pady=(4, 20))

        # Statistics cards
        stats_frame = tk.Frame(content, bg=BG_COLOR)
        stats_frame.pack(fill="x", pady=(0, 25))

        self.total_value = self.create_stat_card(
            stats_frame, "TOTAL TASKS", PRIMARY_COLOR
        )

        self.completed_value = self.create_stat_card(
            stats_frame, "COMPLETED", GREEN
        )

        self.pending_value = self.create_stat_card(
            stats_frame, "PENDING", "#E59B32"
        )

        # Toolbar
        toolbar = tk.Frame(content, bg=BG_COLOR)
        toolbar.pack(fill="x", pady=(0, 15))

        self.search_var = tk.StringVar()

        search_entry = tk.Entry(
            toolbar,
            textvariable=self.search_var,
            font=("Segoe UI", 11),
            bg=WHITE,
            fg=TEXT_COLOR,
            relief="flat",
            bd=0
        )
        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=12,
            padx=(0, 12)
        )

        search_entry.insert(0, "")
        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh_tasks()
        )

        self.create_button(
            toolbar,
            "+ Add Task",
            PRIMARY_COLOR,
            self.add_task
        ).pack(side="right")

        # Table container
        table_card = tk.Frame(
            content,
            bg=WHITE,
            highlightbackground="#E6E5EE",
            highlightthickness=1
        )
        table_card.pack(fill="both", expand=True)

        tk.Label(
            table_card,
            text="TASK OVERVIEW",
            font=("Segoe UI", 11, "bold"),
            bg=WHITE,
            fg=TEXT_COLOR
        ).pack(anchor="w", padx=20, pady=18)

        columns = ("task", "status", "created")

        self.tree = ttk.Treeview(
            table_card,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.tree.heading("task", text="TASK NAME")
        self.tree.heading("status", text="STATUS")
        self.tree.heading("created", text="CREATED DATE")

        self.tree.column("task", width=360, anchor="w")
        self.tree.column("status", width=140, anchor="center")
        self.tree.column("created", width=150, anchor="center")

        self.tree.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 10)
        )

        self.tree.tag_configure(
            "completed",
            foreground=GREEN
        )

        self.tree.tag_configure(
            "pending",
            foreground=TEXT_COLOR
        )

        # Action buttons
        actions = tk.Frame(content, bg=BG_COLOR)
        actions.pack(fill="x", pady=18)

        self.create_button(
            actions, "✓ Toggle Status", GREEN,
            self.toggle_status
        ).pack(side="left", padx=(0, 8))

        self.create_button(
            actions, "Edit Task", "#55516D",
            self.update_task
        ).pack(side="left", padx=8)

        self.create_button(
            actions, "Delete Task", RED,
            self.delete_task
        ).pack(side="left", padx=8)

        # Footer
        tk.Label(
            content,
            text="TaskFlow  |  Built with Python and Tkinter",
            font=("Segoe UI", 9),
            bg=BG_COLOR,
            fg=MUTED_COLOR
        ).pack(anchor="e")

    # ==============================
    # SIDEBAR LABEL
    # ==============================

    def sidebar_label(self, parent, text):

        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 11),
            bg=SIDEBAR_COLOR,
            fg=WHITE,
            anchor="w",
            padx=25,
            pady=12
        ).pack(fill="x")

    # ==============================
    # STATISTICS CARD
    # ==============================

    def create_stat_card(self, parent, title, color):

        card = tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground="#E6E5EE",
            highlightthickness=1
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 12)
        )

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 9, "bold"),
            bg=WHITE,
            fg=MUTED_COLOR
        ).pack(anchor="w", padx=18, pady=(15, 5))

        value = tk.Label(
            card,
            text="0",
            font=("Segoe UI", 25, "bold"),
            bg=WHITE,
            fg=color
        )
        value.pack(anchor="w", padx=18, pady=(0, 15))

        return value

    # ==============================
    # BUTTON CREATION
    # ==============================

    def create_button(self, parent, text, color, command):

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=color,
            fg=WHITE,
            activebackground=color,
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=16,
            pady=10
        )

    # ==============================
    # REFRESH TASKS
    # ==============================

    def refresh_tasks(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        search_text = self.search_var.get().strip().lower()

        for index, task in enumerate(self.tasks):

            task_name = task.get("name", "Untitled")
            completed = task.get("completed", False)
            created = task.get("created", "Not available")

            if search_text and search_text not in task_name.lower():
                continue

            status = "Completed" if completed else "Pending"

            tag = "completed" if completed else "pending"

            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(task_name, status, created),
                tags=(tag,)
            )

        total = len(self.tasks)
        completed_count = sum(
            1 for task in self.tasks if task.get("completed", False)
        )
        pending_count = total - completed_count

        self.total_value.config(text=str(total))
        self.completed_value.config(text=str(completed_count))
        self.pending_value.config(text=str(pending_count))

    # ==============================
    # SELECTED TASK
    # ==============================

    def get_selected_index(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a task first."
            )
            return None

        return int(selected[0])

    # ==============================
    # ADD TASK
    # ==============================

    def add_task(self):

        task_name = simpledialog.askstring(
            "Add New Task",
            "Enter your task name:",
            parent=self.root
        )

        if task_name is None:
            return

        task_name = task_name.strip()

        if not task_name:
            messagebox.showwarning(
                "Invalid Task",
                "Task name cannot be empty."
            )
            return

        task = {
            "name": task_name,
            "completed": False,
            "created": datetime.now().strftime("%d-%m-%Y")
        }

        self.tasks.append(task)
        self.save_tasks()
        self.refresh_tasks()

        messagebox.showinfo(
            "Success",
            "Task added successfully!"
        )

    # ==============================
    # UPDATE TASK
    # ==============================

    def update_task(self):

        index = self.get_selected_index()

        if index is None:
            return

        old_name = self.tasks[index].get("name", "")

        new_name = simpledialog.askstring(
            "Update Task",
            "Enter the new task name:",
            initialvalue=old_name,
            parent=self.root
        )

        if new_name is None:
            return

        new_name = new_name.strip()

        if not new_name:
            messagebox.showwarning(
                "Invalid Task",
                "Task name cannot be empty."
            )
            return

        self.tasks[index]["name"] = new_name

        self.save_tasks()
        self.refresh_tasks()

        messagebox.showinfo(
            "Success",
            "Task updated successfully!"
        )

    # ==============================
    # DELETE TASK
    # ==============================

    def delete_task(self):

        index = self.get_selected_index()

        if index is None:
            return

        task_name = self.tasks[index].get("name", "Untitled")

        confirm = messagebox.askyesno(
            "Delete Task",
            f"Are you sure you want to delete '{task_name}'?"
        )

        if confirm:

            self.tasks.pop(index)

            self.save_tasks()
            self.refresh_tasks()

            messagebox.showinfo(
                "Deleted",
                "Task deleted successfully!"
            )

    # ==============================
    # TOGGLE TASK STATUS
    # ==============================

    def toggle_status(self):

        index = self.get_selected_index()

        if index is None:
            return

        current_status = self.tasks[index].get("completed", False)

        self.tasks[index]["completed"] = not current_status

        self.save_tasks()
        self.refresh_tasks()

        messagebox.showinfo(
            "Success",
            "Task status updated successfully!"
        )


# ==============================
# RUN APPLICATION
# ==============================

if __name__ == "__main__":

    root = tk.Tk()

    app = TodoApp(root)

    root.mainloop()
