import tkinter as tk
from tkinter import ttk, messagebox
from analysis import (
    get_session,
    get_driver_name,
    fastest_lap,
    speed_graph,
    brake_vs_acceleration,
    speed_and_gear,
    tire_compound_diff,
    show_track,
    show_race_animate,
    fastest_lap_differences,
    lap_time_differences,
    driver_diff_graph,
)

def load_race():
    global session, fastest, name

    try:
        year = int(year_entry.get())
        gp = gp_entry.get()
        identifier = session_entry.get()
        driver = driver_entry.get().upper()

        print("Loading session...")
        session = get_session(year, gp, identifier)

        print("Getting driver name...")
        name = get_driver_name(session, driver)

        print("Getting fastest lap...")
        fastest = fastest_lap(session, driver)

        status_label.config(text="Race loaded successfully!")

    except Exception as e:
        messagebox.showerror("Error", str(e))


def show_speed():
    if fastest is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    data = fastest.get_telemetry()

    speed_graph(data, name, int(year_entry.get()), gp_entry.get())


def show_braking():
    if fastest is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    brake_vs_acceleration(fastest)


def show_gears():
    if fastest is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    speed_and_gear(fastest)

def show_tires():
    if session is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    tire_compound_diff(session)

def show_track_map():
    if session is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    show_track(int(year_entry.get()), gp_entry.get(), session_entry.get())

def show_animation():
    global race_animation

    if session is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    race_animation = show_race_animate(session)

def show_fastest_difference():
    if fastest is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    driver2 = driver2_entry.get().strip().upper()
    result = fastest_lap_differences(session, fastest["Driver"], driver2)
    messagebox.showinfo(
        "Fastest Lap Difference",
        f"Faster driver: {result['Faster Driver']}\n"
        f"Difference: {result['Difference']:.3f} seconds",
    )

def show_lap_differences():
    if fastest is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    driver2 = driver2_entry.get().strip().upper()
    result = lap_time_differences(session, fastest["Driver"], driver2)

    window = tk.Toplevel(root)
    window.title("Lap Time Differences")
    output = tk.Text(window)
    output.insert("1.0", result.to_string(index=False))
    output.pack()

def show_driver_comparison():
    if fastest is None:
        messagebox.showwarning("Warning", "Load a race first.")
        return

    driver2 = driver2_entry.get().strip().upper()
    driver_diff_graph(session, fastest["Driver"], driver2)

# Window
root = tk.Tk()
root.title("F1 Analyzer")
root.geometry("500x550")

session = None
fastest = None
name = None
driver2 = None

title = tk.Label(root, text="F1 Analyzer", font=("Arial", 22))
title.pack(pady=20)

# Race information
tk.Label(root, text="Year").pack()
year_entry = tk.Entry(root)
year_entry.pack()
year_entry.insert(0, "2024")

tk.Label(root, text="Grand Prix").pack()
gp_entry = tk.Entry(root)
gp_entry.pack()
gp_entry.insert(0, "Monaco")

tk.Label(root, text="Session").pack()
session_entry = tk.Entry(root)
session_entry.pack()
session_entry.insert(0, "R")

tk.Label(root, text="Driver Abbreviation").pack()
driver_entry = tk.Entry(root)
driver_entry.pack()
driver_entry.insert(0, "VER")

tk.Label(root, text="Driver 2 Abbreviation").pack()
driver2_entry = tk.Entry(root)
driver2_entry.pack()

# Load button
tk.Button(root, text="Load Race", command=load_race).pack(pady=15)

# Graph buttons
tk.Button(root, text="Speed Graph", command=show_speed).pack(pady=5)

tk.Button(root, text="Brake vs Acceleration", command=show_braking).pack(pady=5)

tk.Button(root, text="Speed and Gear", command=show_gears).pack(pady=5)

tk.Button(root, text="Tire Compounds", command=show_tires).pack()

tk.Button(root, text="Track Map", command=show_track_map).pack()

tk.Button(root, text="Race Animation", command=show_animation).pack()

tk.Button(root, text="Fastest Lap Difference", command=show_fastest_difference).pack()

tk.Button(root, text="Lap Time Differences", command=show_lap_differences).pack()

tk.Button(root, text="Driver Comparison Graph", command=show_driver_comparison).pack()

# Status
status_label = tk.Label(root, text="No race loaded")
status_label.pack(pady=20)

root.mainloop()