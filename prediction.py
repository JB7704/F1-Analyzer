import numpy as np
import pandas as pd
import joblib
import fastf1

from analysis import get_session
from sklearn.linear_model import LogisticRegression

def collect_race_data(year, gp):

    race = fastf1.get_session(year, gp, "R")

    race.load(
        laps=False,
        telemetry=False,
        weather=False,
        messages=False
    )

    data = race.results[
        ["Abbreviation", "GridPosition", "Position"]
    ].copy()

    data = data.rename(columns={
        "Abbreviation": "Driver"
    })

    data["Year"] = year
    data["GrandPrix"] = gp
    data["Won"] = (data["Position"] == 1).astype(int)

    return data

def create_training_data():
    all_data = []

    for year in range(2022, 2025):
        for gp in ["British Grand Prix",
                   "Belgian Grand Prix",
                   "Italian Grand Prix"]:
            try:
                data = collect_race_data(year, gp)

                if data["Won"].sum() == 1:
                    all_data.append(data)
                    print(f"Collected {year} {gp}")

            except Exception as e:
                print(f"Failed {year} {gp}: {e}")

    if not all_data:
        raise ValueError("No training data collected")

    training_data = pd.concat(all_data, ignore_index=True)
    training_data.to_csv("training_data.csv", index=False)

    return training_data


FEATURES = [
    "GridPosition",
]


def train_model():
    data = pd.read_csv("training_data.csv")
    data = data.dropna(subset=["GridPosition", "Won"])

    X = data[["GridPosition"]]
    y = data["Won"]

    model = LogisticRegression()
    model.fit(X, y)

    joblib.dump(model, "winner_model.joblib")

    return model

def predict_winner(year, gp):
    session = fastf1.get_session(year, gp, "Q")
    session.load(laps=False, telemetry=False,
                 weather=False, messages=False)

    drivers = session.results[["Abbreviation", "Position"]].rename(
        columns={
            "Abbreviation": "Driver",
            "Position": "GridPosition"
        }
    )

    drivers = drivers.dropna(subset=["GridPosition"])

    model = joblib.load("winner_model.joblib")

    probabilities = model.predict_proba(drivers[["GridPosition"]])[:, 1]

    drivers["WinProbability"] = probabilities / probabilities.sum() * 100

    return drivers.sort_values("WinProbability", ascending=False)


if __name__ == "__main__":
    train_model()
    print(predict_winner(2024, "Bahrain Grand Prix"))
