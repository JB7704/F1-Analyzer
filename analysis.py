
import fastf1
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np

# Cache setup
if not os.path.exists("cache"):
    os.makedirs("cache")

fastf1.Cache.enable_cache("cache")


def get_session(year, gp, identifier):
    session = fastf1.get_session(year, gp, identifier)
    session.load(laps=True, telemetry=True, weather=True)

    print(session.results[["Abbreviation", "FullName", "TeamName"]])
    return session


def get_driver_name(session, driver_abr):
    driver_info = session.get_driver(driver_abr)
    return driver_info["FullName"]


def fastest_lap(session, driver_abr):
    total_laps = session.laps.pick_drivers(driver_abr)

    print(total_laps[["LapNumber", "LapTime", "Compound", "TyreLife"]])

    fastest = total_laps.pick_fastest()

    if fastest is None or fastest.empty:
        raise ValueError(f"No valid fastest lap found for {driver_abr}")

    return fastest

def fastest_lap_differences(session, driver_a, driver_b):

    lap_a = fastest_lap(session, driver_a)
    lap_b = fastest_lap(session, driver_b)

    time_a = lap_a["LapTime"].total_seconds()
    time_b = lap_b["LapTime"].total_seconds()

    difference = abs(time_a - time_b)

    if time_a < time_b:
        faster = driver_a
    elif time_b < time_a:
        faster = driver_b
    else:
        faster = "Tie"

    return {
        "Driver A": driver_a,
        "Driver B": driver_b,
        "Lap A": time_a,
        "Lap B": time_b,
        "Difference": difference,
        "Faster Driver": faster
    }


def telemetry(fastest):
    data = fastest.get_telemetry()

    print(data[["Time", "Speed", "Throttle", "Brake", "nGear"]].head(20))
    return data


# Compare braking and acceleration
def brake_vs_acceleration(fastest):
    data = fastest.get_telemetry()

    plt.figure(figsize=(12, 5))

    plt.plot(data["Distance"], data["Throttle"], label="Throttle")
    plt.plot(
        data["Distance"],
        data["Brake"].astype(float) * 100,
        label="Brake"
    )

    plt.xlabel("Distance (m)")
    plt.ylabel("Throttle / Brake (%)")
    plt.title("Braking vs Acceleration")
    plt.legend()
    plt.grid(True)
    plt.show()


# Compare fastest lap times
def lap_time_differences(session, driver1, driver2):

    laps1 = session.laps.pick_drivers(driver1)
    laps2 = session.laps.pick_drivers(driver2)

    laps1 = laps1[["LapNumber", "LapTime"]].dropna()
    laps2 = laps2[["LapNumber", "LapTime"]].dropna()

    laps1 = laps1.rename(columns={"LapTime": driver1})
    laps2 = laps2.rename(columns={"LapTime": driver2})

    comparison = pd.merge(
        laps1,
        laps2,
        on="LapNumber",
        how="inner"
    )

    if comparison.empty:
        raise ValueError("No matching laps found")

    comparison[driver1] = comparison[driver1].dt.total_seconds()
    comparison[driver2] = comparison[driver2].dt.total_seconds()

    comparison["Difference"] = (comparison[driver1] - comparison[driver2])

    return comparison


# Compare speed and gear
def speed_and_gear(fastest):
    data = fastest.get_telemetry()

    fig, ax1 = plt.subplots(figsize=(12, 5))

    ax1.plot(data["Distance"], data["Speed"], label="Speed")
    ax1.set_xlabel("Distance (m)")
    ax1.set_ylabel("Speed (km/h)")

    ax2 = ax1.twinx()
    ax2.plot(
        data["Distance"],
        data["nGear"],
        label="Gear",
        linestyle="--"
    )
    ax2.set_ylabel("Gear")
    ax2.set_ylim(0, 9)

    plt.title("Speed and Gear Comparison")
    fig.tight_layout()
    plt.show()


# Compare tire compounds
def tire_compound_diff(session):
    laps = session.laps.copy()

    compounds = {
        "SOFT": 1,
        "MEDIUM": 2,
        "HARD": 3
    }

    laps["CompoundNumber"] = laps["Compound"].map(compounds)
    laps["LapSeconds"] = laps["LapTime"].dt.total_seconds()

    laps = laps.dropna(subset=["CompoundNumber", "LapSeconds"])

    if laps.empty:
        print("No valid tire compound data found.")
        return

    averages = laps.groupby("CompoundNumber")["LapSeconds"].mean()

    plt.figure(figsize=(8, 5))
    plt.bar(averages.index, averages.values)

    plt.xticks([1, 2, 3], ["Soft", "Medium", "Hard"])
    plt.xlabel("Tire Compound")
    plt.ylabel("Average Lap Time (seconds)")
    plt.title("Tire Compound Comparison")
    plt.grid(axis="y")
    plt.show()


# Compare lap times between two drivers
def driver_diff_graph(session, driver1, driver2):

    comparison = lap_time_differences(session, driver1, driver2)

    plt.figure(figsize=(12, 5))

    plt.plot(
        comparison["LapNumber"],
        comparison[driver1],
        label=driver1,
        color="blue"
    )

    plt.plot(
        comparison["LapNumber"],
        comparison[driver2],
        label=driver2,
        color="red"
    )

    plt.xlabel("Lap Number")
    plt.ylabel("Lap Time (seconds)")
    plt.title(f"{driver1} vs {driver2} - Lap Time Comparison")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


# Speed graph
def speed_graph(data, name, year, gp):
    plt.figure(figsize=(12, 5))

    plt.plot(data["Distance"], data["Speed"])

    plt.xlabel("Distance (m)")
    plt.ylabel("Speed (km/h)")
    plt.title(f"{name} Fastest Lap - {year}, {gp}")
    plt.grid(True)
    plt.show()

def show_track( year, gp, identifier):
    session = get_session(year, gp, identifier)
    circuit_info = session.get_circuit_info()
    lap = session.laps.pick_fastest()
    pos = lap.get_pos_data()
    fig, ax = plt.subplots(figsize=(10, 5), facecolor='white')
    track = pos.loc[:, ('X', 'Y')].to_numpy()

    track_angle = circuit_info.rotation / 180 * np.pi

    offset_vector = [500, 0]
    rotated_track = rotate(track, angle=track_angle)
    plt.plot(rotated_track[:, 0], rotated_track[:, 1], color='tab:orange')

    for _, corner in circuit_info.corners.iterrows():
        txt = f"{corner['Number']}{corner['Letter']}"

        offset_angle = corner['Angle'] / 180 * np.pi

        offset_x, offset_y = rotate(offset_vector, angle=offset_angle)

        text_x = corner['X'] + offset_x
        text_y = corner['Y'] + offset_y

        text_x, text_y = rotate([text_x, text_y], angle=track_angle)

        track_x, track_y = rotate([corner['X'], corner['Y']], angle=track_angle)

        plt.scatter(text_x, text_y, color='yellow', s=140)

        plt.plot([track_x, text_x], [track_y, text_y], color='green')

        plt.text(text_x, text_y, txt, va='center_baseline', ha='center', size='small', color='black')
    plot_title = f"{year} | {gp} | {session.event['Location']} "

    plt.title(plot_title, color='black', fontsize=16)
    plt.xticks([])
    plt.yticks([])
    plt.axis('equal')

    plt.show()

def rotate(xy, *, angle):
    rot_mat = np.array([[np.cos(angle), np.sin(angle)],
                        [-np.sin(angle), np.cos(angle)]])
    return np.matmul(xy, rot_mat)

def update_frame(frame_time, driver_data, dots):

    for driver, data in driver_data.items():
        times = data['time']

        if frame_time < times[0] or frame_time > times[-1]:
            dots[driver].set_data([], [])
            continue

        index = np.searchsorted(times, frame_time)

        if index >= len(times):
            index = len(times) - 1

        elif index > 0:
            before = times[index - 1]
            after = times[index]

            if abs(frame_time - before) < abs(after - frame_time):
                index -= 1

        x = data['x'][index]
        y = data['y'][index]

        dots[driver].set_data([x], [y])

    return list(dots.values())

def show_race_animate(session):
    drivers = session.drivers
    all_telemetry = {}

    for driver in drivers:
        driver_laps = session.laps.pick_drivers(driver)

        # Skip drivers without laps
        if driver_laps.empty:
            print(f"Skipping driver {driver}: No laps found")
            continue

        try:
            telemetry = driver_laps.get_telemetry()

            # Skip drivers without telemetry
            if telemetry.empty:
                print(f"Skipping driver {driver}: No telemetry found")
                continue

            df = telemetry[['SessionTime', 'X', 'Y', 'Speed', 'Source']].copy()
            df['TimeSeconds'] = df['SessionTime'].dt.total_seconds()
            df = df.dropna(subset=['TimeSeconds', 'X', 'Y'])

            if df.empty:
                print(f"Skipping driver {driver}: No valid position data")
                continue

            df = df.sort_values('TimeSeconds').reset_index(drop=True)

            all_telemetry[driver] = df

        except (ValueError, KeyError) as e:
            print(f"Skipping driver {driver}: {e}")
            continue

    drivers = list(all_telemetry.keys())

    if not drivers:
        print("No valid driver telemetry available.")
        return None

    fig, ax = plt.subplots(figsize=(10, 10))

    circuit_telemetry = all_telemetry[drivers[0]]

    ax.plot(
        circuit_telemetry['X'],
        circuit_telemetry['Y'],
        color='gray',
        alpha=0.3
    )

    dots = {}

    for driver in drivers:
        dots[driver], = ax.plot(
            [], [],
            'o',
            label=driver,
            markersize=8
        )

    ax.legend()
    ax.set_axis_off()
    ax.set_aspect('equal')

    start_time = min(
        df['TimeSeconds'].min()
        for df in all_telemetry.values()
    )

    end_time = max(
        df['TimeSeconds'].max()
        for df in all_telemetry.values()
    )

    driver_data = {}

    for driver in drivers:
        df = all_telemetry[driver]

        driver_data[driver] = {
            'time': df['TimeSeconds'].to_numpy(),
            'x': df['X'].to_numpy(),
            'y': df['Y'].to_numpy()
        }

    ani = animation.FuncAnimation(
        fig,
        update_frame,
        frames=np.arange(start_time, end_time, 1.0),
        fargs=(driver_data, dots),
        interval=50,
        blit=True,
    )

    plt.show()
    return ani


def main():

    year = int(input("Year of the race? "))
    gp = input("Which Grand Prix? ")
    identifier = input("Session caller? ").strip().upper()

    session = get_session(year, gp, identifier)

    driver1 = input("Driver 1 abbreviation? ").strip().upper()
    driver2 = input("Driver 2 abbreviation (optional)? ").strip().upper()

    name = get_driver_name(session, driver1)
    fastest = fastest_lap(session, driver1)
    driver_telemetry = telemetry(fastest)

    speed_graph(driver_telemetry, name, year, gp)
    brake_vs_acceleration(fastest)
    speed_and_gear(fastest)

    if driver2 and driver1 != driver2:

        print(fastest_lap_differences(session, driver1, driver2))

        print(lap_time_differences(session, driver1, driver2))

        driver_diff_graph(session, driver1, driver2)

    tire_compound_diff(session)
    show_track(year, gp, identifier)
    ani = show_race_animate(session)

    return ani



if __name__ == "__main__":
    main()
