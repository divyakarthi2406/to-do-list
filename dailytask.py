import streamlit as st
from datetime import datetime, timedelta
import pandas as pd
import json
import os

st.set_page_config(page_title="Task Manager", layout="centered")

DAILY_FILE = "daily_tasks.json"
NOTES_FILE = "notes_tasks.json"

# ---------- Helpers ----------
def load_data(file):
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return []

def save_data(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=2)

# ---------- Session State ----------
if "daily_tasks" not in st.session_state:
    st.session_state.daily_tasks = load_data(DAILY_FILE)

if "notes_tasks" not in st.session_state:
    st.session_state.notes_tasks = load_data(NOTES_FILE)

if "new_daily_task" not in st.session_state:
    st.session_state.new_daily_task = ""

if "new_note_task" not in st.session_state:
    st.session_state.new_note_task = ""

# Backward compatibility
for task in st.session_state.daily_tasks:
    task.setdefault("done_dates", [])

# ---------- Tabs ----------
tab1, tab2 = st.tabs(["🗓️ Daily Tasks", "📝 Notes"])

# ==================================================
# 🗓️ DAILY TASK TRACKER (UNCHANGED LOGIC)
# ==================================================
with tab1:
    st.title("Everyday Task Tracker")

    def add_daily_task():
        if st.session_state.new_daily_task.strip():
            st.session_state.daily_tasks.append({
                "task": st.session_state.new_daily_task.strip(),
                "done_dates": []
            })
            st.session_state.new_daily_task = ""
            save_data(DAILY_FILE, st.session_state.daily_tasks)

    st.text_input("Enter your daily task", key="new_daily_task")
    st.button("Add Task", on_click=add_daily_task)

    st.divider()

    today = datetime.today().strftime("%Y-%m-%d")

    for i, task in enumerate(st.session_state.daily_tasks):
        col1, col2 = st.columns([4, 1])

        with col1:
            checked = st.checkbox(
                task["task"],
                key=f"daily_{i}_{today}",
                value=today in task["done_dates"]
            )
            if checked and today not in task["done_dates"]:
                task["done_dates"].append(today)
                save_data(DAILY_FILE, st.session_state.daily_tasks)
            elif not checked and today in task["done_dates"]:
                task["done_dates"].remove(today)
                save_data(DAILY_FILE, st.session_state.daily_tasks)

        with col2:
            if st.button("❌", key=f"daily_del_{i}"):
                st.session_state.daily_tasks.pop(i)
                save_data(DAILY_FILE, st.session_state.daily_tasks)
                st.rerun()

    st.divider()

    # Rolling 5-day view
    start_date = datetime.today()
    dates = [(start_date + timedelta(days=i)) for i in range(5)]
    labels = [d.strftime("%d %b") for d in dates]
    keys = [d.strftime("%Y-%m-%d") for d in dates]

    table = []
    for task in st.session_state.daily_tasks:
        row = [task["task"]]
        for k in keys:
            row.append("✅" if k in task["done_dates"] else "")
        table.append(row)

    df = pd.DataFrame(table, columns=["Task"] + labels)
    st.table(df)

# ==================================================
# 📝 NOTES PAGE (WITH COMPLETED TASKS)
# ==================================================
with tab2:
    st.title("Notes Planner")

    def add_note_task():
        if st.session_state.new_note_task.strip():
            st.session_state.notes_tasks.append({
                "task": st.session_state.new_note_task.strip(),
                "date": st.session_state.note_date.strftime("%Y-%m-%d"),
                "completed": False
            })
            st.session_state.new_note_task = ""
            save_data(NOTES_FILE, st.session_state.notes_tasks)

    st.text_input("Add task", key="new_note_task")
    st.date_input("Select date", key="note_date", value=datetime.today())
    st.button("Add Note Task", on_click=add_note_task)

    st.divider()

    today = datetime.today().date()

    current, due, upcoming, completed = [], [], [], []

    for task in st.session_state.notes_tasks:
        d = datetime.strptime(task["date"], "%Y-%m-%d").date()
        if task["completed"]:
            completed.append(task)
        elif d == today:
            current.append(task)
        elif d < today:
            due.append(task)
        else:
            upcoming.append(task)

    def show_section(title, tasks):
        st.subheader(title)
        if not tasks:
            st.caption("No tasks here")
            return

        for i, task in enumerate(tasks):
            col1, col2 = st.columns([4, 1])

            with col1:
                new_value = st.checkbox(
                    f"{task['task']} ({task['date']})",
                    value=task["completed"],
                    key=f"{title}_{i}"
                )

                if new_value != task["completed"]:
                    task["completed"] = new_value
                    save_data(NOTES_FILE, st.session_state.notes_tasks)
                    st.rerun()  # 🔥 instant move

            with col2:
                if st.button("❌", key=f"note_del_{title}_{i}"):
                    st.session_state.notes_tasks.remove(task)
                    save_data(NOTES_FILE, st.session_state.notes_tasks)
                    st.rerun()

    show_section("📍 Current Tasks", current)
    show_section("⚠️ Due Tasks", due)
    show_section("⏳ Upcoming Tasks", upcoming)
    show_section("✅ Completed Tasks", completed)