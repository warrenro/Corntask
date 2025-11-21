import tkinter as tk
from tkinter import ttk, messagebox
import schedule
import time
import threading
import logging
from datetime import datetime

# --- Logging Setup ---
logging.basicConfig(level=logging.INFO, filename='corntask.log',
                    format='%(asctime)s - %(levelname)s - %(message)s')

class CornTaskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CornTask - Task Scheduler")
        self.root.geometry("800x600")

        self.jobs = {}
        self.job_id_counter = 0

        self.create_widgets()
        self.start_scheduler()

    def create_widgets(self):
        # --- Main Panes ---
        paned_window = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True)

        form_frame = ttk.Frame(paned_window, padding="10")
        paned_window.add(form_frame, weight=1)

        list_frame = ttk.Frame(paned_window, padding="10")
        paned_window.add(list_frame, weight=2)

        # --- Task Creation Form (Left Pane) ---
        form_label = ttk.Label(form_frame, text="Create New Task", font=("Helvetica", 16, "bold"))
        form_label.pack(pady=10)

        # Command
        ttk.Label(form_frame, text="Command to run:").pack(anchor=tk.W)
        self.command_entry = ttk.Entry(form_frame, width=40)
        self.command_entry.pack(fill=tk.X, pady=5)
        self.command_entry.insert(0, "echo 'Hello from CornTask'")

        # Schedule Type
        ttk.Label(form_frame, text="Schedule Type:").pack(anchor=tk.W)
        self.schedule_type = ttk.Combobox(form_frame, values=["Every X Seconds", "Every X Minutes", "Every X Hours", "Daily", "Weekly"])
        self.schedule_type.pack(fill=tk.X, pady=5)
        self.schedule_type.set("Every X Seconds")
        self.schedule_type.bind("<<ComboboxSelected>>", self.update_schedule_options)


        # Schedule Options Frame
        self.options_frame = ttk.Frame(form_frame)
        self.options_frame.pack(fill=tk.X, pady=5)
        self.update_schedule_options(None) # Initial setup

        # Effective Date
        ttk.Label(form_frame, text="Effective Date (YYYY-MM-DD HH:MM):").pack(anchor=tk.W)
        self.effective_date_entry = ttk.Entry(form_frame)
        self.effective_date_entry.pack(fill=tk.X, pady=5)
        self.effective_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))


        # Add Task Button
        add_button = ttk.Button(form_frame, text="Add Task", command=self.add_task)
        add_button.pack(pady=20)

        # --- Task List (Right Pane) ---
        list_label = ttk.Label(list_frame, text="Scheduled Tasks", font=("Helvetica", 16, "bold"))
        list_label.pack(pady=10)

        self.tree = ttk.Treeview(list_frame, columns=("ID", "Command", "Schedule", "Next Run"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Command", text="Command")
        self.tree.heading("Schedule", text="Schedule")
        self.tree.heading("Next Run", text="Next Run")
        self.tree.column("ID", width=40, anchor=tk.CENTER)
        self astounding.tree.column("Command", width=200)
        self.tree.column("Schedule", width=150)
        self.tree.column("Next Run", width=150)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Delete Task Button
        delete_button = ttk.Button(list_frame, text="Delete Selected Task", command=self astounding.delete_task)
        delete_button.pack(pady=10)


    def update_schedule_options(self, event):
        # Clear previous options
        for widget in self.options_frame.winfo_children():
            widget.destroy()

        schedule_type = self.schedule_type.get()

        if "Every X" in schedule_type:
            ttk.Label(self.options_frame, text="Interval:").pack(side=tk.LEFT, padx=5)
            self.interval_entry = ttk.Entry(self.options_frame, width=5)
            self.interval_entry.pack(side=tk.LEFT)
            self.interval_entry.insert(0, "10")
        elif schedule_type == "Daily":
            ttk.Label(self.options_frame, text="At (HH:MM):").pack(side=tk.LEFT, padx=5)
            self.time_entry = ttk.Entry(self.options_frame, width=8)
            self.time_entry.pack(side=tk.LEFT)
            self.time_entry.insert(0, "10:30")
        elif schedule_type == "Weekly":
            ttk.Label(self.options_frame, text="Day:").pack(side=tk.LEFT, padx=5)
            self.day_combobox = ttk.Combobox(self.options_frame, values=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], width=10)
            self.day_combobox.pack(side=tk.LEFT, padx=5)
            self.day_combobox.set("Monday")
            ttk.Label(self.options_frame, text="At (HH:MM):").pack(side=tk.LEFT, padx=5)
            self.time_entry = ttk.Entry(self.options_frame, width=8)
            self.time_entry.pack(side=tk.LEFT)
            self.time_entry.insert(0, "09:00")


    def add_task(self):
        command = self.command_entry.get()
        schedule_type = self.schedule_type.get()
        effective_date_str = self.effective_date_entry.get()

        if not command:
            messagebox.showerror("Error", "Command cannot be empty.")
            return

        try:
            effective_date = datetime.strptime(effective_date_str, "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showerror("Error", "Invalid effective date format. Use YYYY-MM-DD HH:MM.")
            return

        if datetime.now() < effective_date:
            # Schedule the activation of the job
            delay = (effective_date - datetime.now()).total_seconds()
            threading.Timer(delay, lambda: self.create_scheduled_job(command, schedule_type)).start()
            schedule_str = f"Activates on {effective_date_str}"
            next_run_str = "Pending Activation"
            self.add_task_to_tree(command, schedule_str, next_run_str)
            logging.info(f"Task '{command}' scheduled to activate on {effective_date_str}.")
        else:
            # Add immediately
            self.create_scheduled_job(command, schedule_type)


    def create_scheduled_job(self, command, schedule_type):
        job_instance = None
        schedule_str = ""
        try:
            if schedule_type == "Every X Seconds":
                interval = int(self.interval_entry.get())
                job_instance = schedule.every(interval).seconds.do(self.run_command, command)
                schedule_str = f"Every {interval} seconds"
            elif schedule_type == "Every X Minutes":
                interval = int(self.interval_entry.get())
                job_instance = schedule.every(interval).minutes.do(self.run_command, command)
                schedule_str = f"Every {interval} minutes"
            elif schedule_type == "Every X Hours":
                interval = int(self.interval_entry.get())
                job_instance = schedule.every(interval).hours.do(self.run_command, command)
                schedule_str = f"Every {interval} hours"
            elif schedule_type == "Daily":
                time_str = self.time_entry.get()
                job_instance = schedule.every().day.at(time_str).do(self.run_command, command)
                schedule_str = f"Daily at {time_str}"
            elif schedule_type == "Weekly":
                day = self.day_combobox.get().lower()
                time_str = self.time_entry.get()
                job_instance = getattr(schedule.every(), day).at(time_str).do(self.run_command, command)
                schedule_str = f"Weekly on {day.capitalize()} at {time_str}"

            if job_instance:
                self.job_id_counter += 1
                job_id = self.job_id_counter
                self.jobs[job_id] = job_instance
                logging.info(f"Task '{command}' added with schedule: {schedule_str}")
                self.update_task_list() # Refresh list to show the new job
            else:
                # This handles the case where a future-dated job is being activated
                # We need to find the placeholder and update it.
                # For simplicity, we'll just refresh the whole list.
                self.update_task_list()


        except Exception as e:
            messagebox.showerror("Error", f"Failed to create task: {e}")
            logging.error(f"Failed to create task: {e}")


    def add_task_to_tree(self, command, schedule_str, next_run_str):
        self.job_id_counter += 1
        self.tree.insert("", "end", iid=self.job_id_counter, values=(self.job_id_counter, command, schedule_str, next_run_str))


    def delete_task(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showinfo("Info", "Please select a task to delete.")
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the selected task(s)?"):
            for item_id in selected_item:
                job_id = int(self.tree.item(item_id, "values")[0])
                if job_id in self.jobs:
                    schedule.cancel_job(self.jobs[job_id])
                    del self.jobs[job_id]
                    logging.info(f"Cancelled and deleted job ID {job_id}.")
                self.tree.delete(item_id)
                logging.info(f"Removed task item {item_id} from list.")


    def run_command(self, command_str):
        """Runs the command in a separate thread to avoid blocking the GUI."""
        logging.info(f"Executing: {command_str}")
        try:
            # For simplicity, using os.system. For production, subprocess is better.
            import os
            os.system(command_str)
        except Exception as e:
            logging.error(f"Error executing command '{command_str}': {e}")
        # Note: This is a simple execution. For real apps, you'd want to
        # capture stdout/stderr and display it in the UI.

    def update_task_list(self):
        # Clear existing items
        for i in self.tree.get_children():
            self.tree.delete(i)

        # Re-populate with active jobs
        job_id_map = {v: k for k, v in self.jobs.items()}

        for job in schedule.get_jobs():
            job_id = job_id_map.get(job, "N/A")
            command = job.job_func.args[0] if job.job_func.args else "Unknown"
            schedule_str = self.get_schedule_str(job)
            next_run_str = job.next_run.strftime("%Y-%m-%d %H:%M:%S") if job.next_run else "N/A"
            self.tree.insert("", "end", values=(job_id, command, schedule_str, next_run_str))

    def get_schedule_str(self, job):
        # A helper to format the schedule object into a readable string
        # This is a simplified representation
        return str(job).split('Job(')[1].split(')')[0]


    def scheduler_thread(self):
        while True:
            schedule.run_pending()
            time.sleep(1)

    def start_scheduler(self):
        thread = threading.Thread(target=self astounding.scheduler_thread, daemon=True)
        thread.start()
        self.root.after(1000, self.update_task_list_periodically)

    def update_task_list_periodically(self):
        self.update_task_list()
        self.root.after(5000, self.update_task_list_periodically) # Update every 5 seconds


if __name__ == "__main__":
    root = tk.Tk()
    app = CornTaskApp(root)
    root.mainloop()
