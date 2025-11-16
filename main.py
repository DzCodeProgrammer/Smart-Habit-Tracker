#!/usr/bin/env python3
"""
Smart Habit Tracker (native Python + Tkinter + SQLite)
Save as: habit_tracker.py
Run: python habit_tracker.py
Python: 3.8+
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import sqlite3
from datetime import date, datetime, timedelta
import csv
import calendar
import os

DB_FILE = "habits.db"

# ----------------------------
# Database
# ----------------------------
class HabitDB:
    def __init__(self, db_file=DB_FILE):
        self.conn = sqlite3.connect(db_file)
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            frequency TEXT,
            created TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS completions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_id INTEGER,
            date TEXT,
            FOREIGN KEY(habit_id) REFERENCES habits(id)
        )""")
        self.conn.commit()

    def add_habit(self, name, frequency):
        c = self.conn.cursor()
        c.execute("INSERT INTO habits (name, frequency, created) VALUES (?,?,?)", (name, frequency, datetime.utcnow().isoformat()))
        self.conn.commit()
        return c.lastrowid

    def delete_habit(self, hid):
        c = self.conn.cursor()
        c.execute("DELETE FROM completions WHERE habit_id=?", (hid,))
        c.execute("DELETE FROM habits WHERE id=?", (hid,))
        self.conn.commit()

    def get_habits(self):
        c = self.conn.cursor()
        c.execute("SELECT id,name,frequency,created FROM habits ORDER BY id")
        return c.fetchall()

    def add_completion(self, habit_id, day:date):
        c = self.conn.cursor()
        c.execute("INSERT OR IGNORE INTO completions (habit_id,date) VALUES (?,?)", (habit_id, day.isoformat()))
        self.conn.commit()

    def remove_completion(self, habit_id, day:date):
        c = self.conn.cursor()
        c.execute("DELETE FROM completions WHERE habit_id=? AND date=?", (habit_id, day.isoformat()))
        self.conn.commit()

    def get_completions(self, habit_id, start:date=None, end:date=None):
        q = "SELECT date FROM completions WHERE habit_id=?"
        params = [habit_id]
        if start:
            q += " AND date>=?"
            params.append(start.isoformat())
        if end:
            q += " AND date<=?"
            params.append(end.isoformat())
        c = self.conn.cursor()
        c.execute(q, tuple(params))
        rows = c.fetchall()
        return {date.fromisoformat(r[0]) for r in rows}

# ----------------------------
# Business helpers
# ----------------------------
def compute_streaks(completion_dates:set):
    if not completion_dates:
        return 0, 0
    sorted_dates = sorted(completion_dates)
    longest = 1
    current = 1
    for i in range(1, len(sorted_dates)):
        if (sorted_dates[i] - sorted_dates[i-1]).days == 1:
            current += 1
            longest = max(longest, current)
        else:
            current = 1
    # compute current streak (from most recent backward)
    today = date.today()
    current_streak = 0
    d = today
    while d in completion_dates:
        current_streak += 1
        d = d - timedelta(days=1)
    return current_streak, longest

# ----------------------------
# GUI
# ----------------------------
class HabitTrackerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Habit Tracker")
        self.geometry("1100x700")
        self.minsize(1000,600)
        
        # Colors - define first
        self.PRIMARY_COLOR = "#2E86AB"
        self.SECONDARY_COLOR = "#A23B72"
        self.SUCCESS_COLOR = "#06A77D"
        self.BG_COLOR = "#F5F5F5"
        self.DARK_TEXT = "#2C3E50"
        
        # Setup modern theme
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self._setup_theme()
        
        self.configure(bg=self.BG_COLOR)
        
        self.db = HabitDB()
        self.selected_habit = None
        self.create_widgets()
        self.load_habits()

    def _setup_theme(self):
        """Setup modern color theme for ttk widgets"""
        style = self.style
        
        # Configure colors
        style.configure("TFrame", background=self.BG_COLOR)
        style.configure("TLabel", background=self.BG_COLOR, foreground=self.DARK_TEXT)
        style.configure("Title.TLabel", font=("Segoe UI", 12, "bold"), background=self.BG_COLOR, foreground=self.PRIMARY_COLOR)
        style.configure("Header.TLabel", font=("Segoe UI", 10, "bold"), background=self.BG_COLOR, foreground=self.DARK_TEXT)
        
        # Button styling
        style.configure("TButton", font=("Segoe UI", 9))
        style.map("TButton", 
                  background=[("active", self.SECONDARY_COLOR)],
                  foreground=[("active", "white")])
        
        # Primary button style
        style.configure("Primary.TButton", font=("Segoe UI", 9, "bold"), foreground="white")
        style.map("Primary.TButton",
                  background=[("!active", self.PRIMARY_COLOR), ("active", self.SECONDARY_COLOR)],
                  foreground=[("!active", "white"), ("active", "white")])
        
        # Success button style
        style.configure("Success.TButton", font=("Segoe UI", 9))
        style.map("Success.TButton",
                  background=[("!active", self.SUCCESS_COLOR), ("active", "#048860")],
                  foreground=[("!active", "white"), ("active", "white")])
        
        # Entry styling
        style.configure("TEntry", font=("Segoe UI", 9))

    def create_widgets(self):
        # Top bar - buttons and controls
        top = ttk.Frame(self, padding=12)
        top.pack(side="top", fill="x", pady=(8,4))

        ttk.Button(top, text="✚ Add Habit", command=self.add_habit_dialog, style="Primary.TButton").pack(side="left", padx=2)
        ttk.Button(top, text="🗑 Delete", command=self.delete_habit).pack(side="left", padx=2)
        ttk.Button(top, text="⬇ Export CSV", command=self.export_report, style="Success.TButton").pack(side="left", padx=2)

        # Separator
        ttk.Separator(top, orient="vertical").pack(side="left", fill="y", padx=12)
        
        ttk.Label(top, text="View Month:", style="Header.TLabel").pack(side="left", padx=(0,6))
        self.month_var = tk.StringVar(value=date.today().strftime("%Y-%m"))
        month_entry = ttk.Entry(top, textvariable=self.month_var, width=10)
        month_entry.pack(side="left", padx=(0,4))
        ttk.Button(top, text="Go", command=self.refresh_calendar).pack(side="left", padx=2)

        # Main content area
        main = ttk.Frame(self, padding=10)
        main.pack(fill="both", expand=True)

        # Left panel - Habits list
        left_panel = ttk.Frame(main)
        left_panel.pack(side="left", fill="y", padx=(0,12))
        
        left_header = ttk.Label(left_panel, text="📋 Habits", style="Title.TLabel")
        left_header.pack(anchor="w", pady=(0,8))
        
        # Habit list with scrollbar
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        
        self.habit_list = tk.Listbox(list_frame, width=28, height=20, 
                                      font=("Segoe UI", 10),
                                      bg="#FFFFFF", fg=self.DARK_TEXT,
                                      highlightthickness=0,
                                      yscrollcommand=scrollbar.set)
        self.habit_list.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.habit_list.yview)
        self.habit_list.bind("<<ListboxSelect>>", lambda e: self.on_habit_select())

        # Right panel - Calendar and stats
        right_panel = ttk.Frame(main)
        right_panel.pack(side="left", fill="both", expand=True)

        # Calendar frame
        cal_frame = ttk.Frame(right_panel)
        cal_frame.pack(fill="both", expand=True, padx=8, pady=8)

        self.cal_header = ttk.Label(cal_frame, text="", style="Title.TLabel")
        self.cal_header.pack(anchor="w", pady=(0,8))

        self.cal_grid = ttk.Frame(cal_frame)
        self.cal_grid.pack(fill="both", expand=True)

        # Stats frame
        stat_frame = ttk.Frame(right_panel)
        stat_frame.pack(fill="x", padx=8, pady=8)
        
        stats_header = ttk.Label(stat_frame, text="📊 Stats", style="Title.TLabel")
        stats_header.pack(anchor="w", pady=(0,6))
        
        self.stats_lbl = ttk.Label(stat_frame, text="Select a habit to see stats", 
                                    font=("Segoe UI", 9),
                                    background=self.BG_COLOR, foreground=self.DARK_TEXT,
                                    wraplength=500, justify="left")
        self.stats_lbl.pack(anchor="w", pady=(0,4))

    def load_habits(self):
        self.habit_list.delete(0,"end")
        self.habits = self.db.get_habits()
        for h in self.habits:
            hid, name, freq, created = h
            self.habit_list.insert("end", f"{name} ({freq})")
        if self.habits:
            self.habit_list.select_set(0)
            self.on_habit_select()
        self.refresh_calendar()

    def add_habit_dialog(self):
        name = simpledialog.askstring("New Habit", "Habit name (e.g. Read Quran):", parent=self)
        if not name:
            return
        freq = simpledialog.askstring("Frequency", "Frequency (daily/weekly):", parent=self, initialvalue="daily")
        if not freq:
            freq = "daily"
        hid = self.db.add_habit(name.strip(), freq.strip().lower())
        self.load_habits()

    def delete_habit(self):
        sel = self.habit_list.curselection()
        if not sel:
            messagebox.showinfo("Delete", "Select a habit first")
            return
        idx = sel[0]
        hid = self.habits[idx][0]
        if messagebox.askyesno("Confirm", "Delete selected habit and its history?"):
            self.db.delete_habit(hid)
            self.load_habits()

    def on_habit_select(self):
        sel = self.habit_list.curselection()
        if not sel:
            self.selected_habit = None
            self.stats_lbl.config(text="Select a habit to see stats")
            return
        idx = sel[0]
        self.selected_habit = self.habits[idx]
        self.refresh_calendar()
        self.refresh_stats()

    def refresh_calendar(self):
        # clear grid
        for w in self.cal_grid.winfo_children():
            w.destroy()
        # parse month
        try:
            ym = self.month_var.get()
            y,m = ym.split("-")
            y,m = int(y), int(m)
        except Exception:
            y,m = date.today().year, date.today().month
            self.month_var.set(f"{y}-{m:02d}")
        cal = calendar.monthcalendar(y,m)
        self.cal_header.config(text=f"📅 {calendar.month_name[m]} {y}")
        
        # header weekdays
        days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
        for i,d in enumerate(days):
            is_weekend = i >= 5
            bg_color = "#F0F0F0" if not is_weekend else "#E8E8E8"
            ttk.Label(self.cal_grid, text=d, font=("Segoe UI", 9, "bold"),
                     background=bg_color, foreground=self.PRIMARY_COLOR,
                     borderwidth=1, relief="ridge", anchor="center").grid(row=0, column=i, sticky="nsew", padx=1, pady=1)
        
        # populate dates
        today = date.today()
        for r,row in enumerate(cal, start=1):
            for c,daynum in enumerate(row):
                frm = ttk.Frame(self.cal_grid, borderwidth=1, relief="solid")
                frm.grid(row=r, column=c, sticky="nsew", padx=1, pady=1)
                
                if daynum == 0:
                    continue
                
                # Determine background color
                day_date = date(y,m,daynum)
                if day_date == today:
                    day_bg = "#E3F2FD"  # Light blue for today
                else:
                    day_bg = "#FFFFFF"
                
                frm.configure(style="TFrame")
                
                # Inner frame for better layout
                inner_frame = tk.Frame(frm, bg=day_bg, highlightthickness=0)
                inner_frame.pack(fill="both", expand=True, padx=4, pady=4)
                
                # Day number
                day_label = tk.Label(inner_frame, text=str(daynum), 
                                   font=("Segoe UI", 10, "bold"),
                                   bg=day_bg, fg=self.DARK_TEXT)
                day_label.grid(row=0, column=0, sticky="nw", padx=2, pady=2)
                
                # if habit selected, mark completion checkbox
                if self.selected_habit:
                    hid, name, freq, created = self.selected_habit
                    completed = day_date in self.db.get_completions(hid)
                    
                    var = tk.BooleanVar(value=completed)
                    
                    # Custom checkbox with checkmark
                    checkbox_text = "✓" if completed else "○"
                    checkbox_color = self.SUCCESS_COLOR if completed else "#CCCCCC"
                    
                    cb = tk.Label(inner_frame, text=checkbox_text, 
                                font=("Segoe UI", 12, "bold"),
                                bg=day_bg, fg=checkbox_color, cursor="hand2")
                    cb.grid(row=0, column=1, sticky="ne", padx=2, pady=2)
                    cb.bind("<Button-1>", lambda e, d=day_date, h=hid, v=var: 
                           self._toggle_checkbox(h, d, v, cb, day_bg))
        
        # grid weights
        for i in range(7):
            self.cal_grid.columnconfigure(i, weight=1)
        for i in range(len(cal)+1):
            self.cal_grid.rowconfigure(i, weight=1)

    def _toggle_checkbox(self, hid, day_date, var, cb, day_bg):
        current_completed = day_date in self.db.get_completions(hid)
        new_state = not current_completed
        
        if new_state:
            self.db.add_completion(hid, day_date)
            cb.config(text="✓", fg=self.SUCCESS_COLOR)
        else:
            self.db.remove_completion(hid, day_date)
            cb.config(text="○", fg="#CCCCCC")
        
        self.refresh_stats()

    def refresh_stats(self):
        if not self.selected_habit:
            self.stats_lbl.config(text="Select a habit to see stats")
            return
        hid, name, freq, created = self.selected_habit
        # compute completions overall
        comps = self.db.get_completions(hid)
        total = len(comps)
        # streaks
        current, longest = compute_streaks(comps)
        # completion rate over last 30 days
        end = date.today()
        start = end - timedelta(days=29)
        last30 = {d for d in comps if start <= d <= end}
        rate = (len(last30) / 30) * 100
        
        stats_text = f"""Habit: {name} ({freq.title()})
Total Completions: {total}
Current Streak: {current} days 🔥
Longest Streak: {longest} days 🏆
Last 30 Days: {rate:.1f}% completion"""
        
        self.stats_lbl.config(text=stats_text)

    def export_report(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")], title="Export habit report")
        if not path:
            return
        rows = []
        for hid, name, freq, created in self.db.get_habits():
            comps = sorted(list(self.db.get_completions(hid)))
            comps_iso = [d.isoformat() for d in comps]
            current, longest = compute_streaks(set(comps))
            rows.append([hid, name, freq, created, len(comps), current, longest, ";".join(comps_iso)])
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["id","name","frequency","created","total_completions","current_streak","longest_streak","dates"])
            w.writerows(rows)
        messagebox.showinfo("Export", f"Exported {len(rows)} habits to {path}")

if __name__ == "__main__":
    app = HabitTrackerApp()
    app.mainloop()
