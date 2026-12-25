import os
import numpy as np
import pandas as pd

from file_utils import find_csv_in_folders

DEFAULT_RASAERO_FOLDERS = [
    os.path.join("Resources", "RasAero-raw"),
    "RasAero-raw",
]


def get_csv(file_path=None):
    if file_path is None:
        file_path = find_csv_in_folders(DEFAULT_RASAERO_FOLDERS)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"RasAero file not found: {file_path}")

    df = pd.read_csv(file_path)
    return df, file_path

#nasa atmosphere
def nasa_atmosphere(h):
    h = np.asarray(h)

    T = np.zeros_like(h, dtype=float)
    p = np.zeros_like(h, dtype=float)

    mask1 = h < 11000
    T[mask1] = 15.04 - 0.00649 * h[mask1]
    p[mask1] = 101.29 * ((T[mask1] + 273.1) / 288.08) ** 5.256

    mask2 = (h >= 11000) & (h < 25000)
    T[mask2] = -56.46
    p[mask2] = 22.65 * np.exp(1.73 - 0.000157 * h[mask2])

    mask3 = h >= 25000
    T[mask3] = -131.21 + 0.00299 * h[mask3]
    p[mask3] = 2.488 * ((T[mask3] + 273.1) / 216.6) ** (-11.388)

    rho = p / (0.2869 * (T + 273.1))
    return T, p, rho

def build_flight_events(df):
    events = pd.Series("", index=df.index, dtype="object")

    # ignition = first row
    ignition_idx = df.index.min()
    events.loc[ignition_idx] = "ignition"

    # apogee = max altitude (ft)
    if "Altitude (ft)" in df.columns:
        apogee_idx = df["Altitude (ft)"].idxmax()
        events.loc[apogee_idx] = "Apogee"

    # max-q = 0.5 rho v^2
    if {"Velocity (ft/sec)", "Altitude (ft)"}.issubset(df.columns):

        alt_m = df["Altitude (ft)"] * 0.3048
        _, _, rho = nasa_atmosphere(alt_m)

        v = df["Velocity (ft/sec)"].astype(float)
        q = 0.5 * rho * (v ** 2)

        maxq_idx = q.idxmax()
        events.loc[maxq_idx] = "Max Q"

    if "Angle of Attack (deg)" in df.columns:
        aoa = df["Angle of Attack (deg)"]

        offrail_candidates = df[(aoa.shift(1) == 0) & (aoa != 0)]

        if not offrail_candidates.empty:
            offrail_idx = offrail_candidates.index.min() - 1
            if offrail_idx in df.index:
                events.loc[offrail_idx] = "off rail"

    if "Thrust (lb)" in df.columns:
        thrust = df["Thrust (lb)"]

        burnout_candidates = df[(thrust.shift(1) > 0) & (thrust == 0)]

        if not burnout_candidates.empty:
            burnout_idx = burnout_candidates.index.min()
            events.loc[burnout_idx] = "Burnout"

    if "Flight event" in df.columns:
        drogue_rows = df[df["Flight event"].astype(str).str.contains("Drogue", na=False)]
        if not drogue_rows.empty:
            drogue_idx = drogue_rows.index.min()
            events.loc[drogue_idx] = "Drogue"

    # fallback drogue detection (if no explicit label)
    elif "CD" in df.columns and "Altitude (ft)" in df.columns:
        post_apogee = df.loc[df.index > apogee_idx] if "Altitude (ft)" in df.columns else df
        cd_jump = post_apogee[post_apogee["CD"].diff().abs() > 0.2]

        if not cd_jump.empty:
            drogue_idx = cd_jump.index.min()
            events.loc[drogue_idx] = "Drogue"

    #need to do theoretical main 

    return events

def process_csv(input_file=None, output_file="processed_flight_data.csv"):
    df, resolved_input = get_csv(input_file)
    print(f"Loaded RasAero file: {resolved_input}")

    # altitude conversion
    if "Altitude (ft)" not in df.columns:
        raise ValueError("Missing column: 'Altitude (ft)'")

    df["Altitude (m)"] = df["Altitude (ft)"] * 0.3048

    # NASA atmosphere
    T, p, rho = nasa_atmosphere(df["Altitude (m)"])

    df["Temp NASA"] = T
    df["P NASA"] = p
    df["rho NASA"] = rho

    if "Velocity (ft/sec)" in df.columns:
        velocity_ms = df["Velocity (ft/sec)"].astype(float) * 0.3048
        df["Velocity (m/s)"] = velocity_ms
        df["Dynamic pressure (Pa)"] = 0.5 * rho * (velocity_ms ** 2)

    # Flight event column (LEFT side)
    if "Flight event" in df.columns:
        df["Flight event"] = build_flight_events(df)
    else:
        df.insert(0, "Flight event", build_flight_events(df))

    # save
    df.to_csv(output_file, index=False)
    print(f"Saved processed RasAero data to: {output_file}")

    return df


if __name__ == "__main__":
    process_csv()