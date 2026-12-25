import csv
import os
import re
import pandas as pd
from file_utils import find_csv, find_csv_in_folders

FT_TO_M = 0.3048
FTS_TO_MS = 0.3048
FTS2_TO_MS2 = 0.3048

DEFAULT_OPENROCKET_FOLDERS = [
    os.path.join("Resources", "OpenRocket-raw"),
    "OpenRocket-raw",
]


def normalize_text(text):
    return (
        str(text)
        .replace("\ufeff", "")
        .replace("\u200b", "")
        .replace("\u00a0", " ")
        .replace("​", "")
        .strip()
        .lower()
    )


def clean_all_column_names(df):
    df.columns = [normalize_text(column) for column in df.columns]
    return df


def clean_event_name(event_name):
    return str(event_name).strip().lower()


def find_column(df, possible_names):
    normalized_to_actual = {}

    for column in df.columns:
        normalized_to_actual[normalize_text(column)] = column

    for name in possible_names:
        normalized_name = normalize_text(name)

        if normalized_name in normalized_to_actual:
            return normalized_to_actual[normalized_name]

    raise ValueError(
        "Could not find any of these columns: "
        + str(possible_names)
        + "\nAvailable columns are:\n"
        + "\n".join(str(column) for column in df.columns)
    )


def get_nearest_row_by_time(df, time_column, target_time):
    index = (df[time_column] - target_time).abs().idxmin()
    return df.loc[index]


def read_rasaero_processed(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"RasAero file not found: {file_path}")

    df = pd.read_csv(file_path)
    df = clean_all_column_names(df)
    return df


def read_openrocket_raw(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"OpenRocket file not found: {file_path}")

    header = None
    data_rows = []
    events = {}

    with open(file_path, "r", encoding="utf-8", errors="replace", newline="") as file:
        for raw_line in file:
            line = raw_line.strip()

            if not line:
                continue

            if line.startswith("# Time"):
                header_line = line.lstrip("#").strip()
                header = next(csv.reader([header_line]))
                header = [normalize_text(column) for column in header]

            elif line.startswith("# Event"):
                match = re.search(r"# Event (.+?) occurred at t=([0-9.]+)", line)

                if match:
                    event_name = match.group(1).strip().upper()
                    event_time = float(match.group(2))
                    events[event_name] = event_time

            elif not line.startswith("#"):
                row = next(csv.reader([line]))
                data_rows.append(row)

    if header is None:
        raise ValueError("Could not find the OpenRocket header row. It should start with '# Time'.")

    if not data_rows:
        raise ValueError("No OpenRocket data rows were found.")

    clean_rows = []

    for row in data_rows:
        if len(row) == len(header):
            clean_rows.append(row)

    if not clean_rows:
        raise ValueError("OpenRocket rows were found, but their column count did not match the header.")

    df = pd.DataFrame(clean_rows, columns=header)
    df = clean_all_column_names(df)
    df = df.apply(pd.to_numeric, errors="coerce")

    return df, events


def get_rasaero_columns(rasaero_df):
    return {
        "flight_event": find_column(rasaero_df, ["Flight event"]),
        "time": find_column(rasaero_df, ["Time (sec)", "Time (s)"]),
        "mach": find_column(rasaero_df, ["Mach Number", "Mach"]),
        "cd": find_column(rasaero_df, ["CD", "Drag coefficient"]),
        "stability": find_column(rasaero_df, ["Stability Margin (cal)", "Stability (cal)"]),
        "accel": find_column(rasaero_df, ["Accel (ft/sec^2)", "Acceleration (ft/sec^2)"]),
        "velocity": find_column(rasaero_df, ["Velocity (ft/sec)", "Velocity"]),
        "altitude": find_column(rasaero_df, ["Altitude (ft)"]),
        "rho": find_column(rasaero_df, ["rho NASA"]),
    }


def make_rasaero_output_row(row, columns, event_name):
    velocity_ms = row[columns["velocity"]] * FTS_TO_MS
    accel_ms2 = row[columns["accel"]] * FTS2_TO_MS2
    altitude_m = row[columns["altitude"]] * FT_TO_M
    rho = row[columns["rho"]]

    dynamic_pressure_pa = 0.5 * rho * velocity_ms**2

    return {
        "Flight Event": event_name,
        "Time (s)": row[columns["time"]],
        "Mach Number": row[columns["mach"]],
        "CD": row[columns["cd"]],
        "Stability (cal)": row[columns["stability"]],
        "Accel (m/s^2)": accel_ms2,
        "Velocity (m/s)": velocity_ms,
        "Altitude (m)": altitude_m,
        "Dynamic pressure (Pa)": dynamic_pressure_pa,
    }


def build_rasaero_event_table(rasaero_df):
    columns = get_rasaero_columns(rasaero_df)
    flight_event_col = columns["flight_event"]

    event_rows = rasaero_df[rasaero_df[flight_event_col].notna()].copy()
    event_rows = event_rows[event_rows[flight_event_col].astype(str).str.strip() != ""]

    output_rows = []

    for _, row in event_rows.iterrows():
        event_name = clean_event_name(row[flight_event_col])
        output_rows.append(make_rasaero_output_row(row, columns, event_name))

    rasaero_table = pd.DataFrame(output_rows)
    rasaero_table = add_calculated_rasaero_events(rasaero_table, rasaero_df, columns)

    return rasaero_table


def add_calculated_rasaero_events(rasaero_table, rasaero_df, columns):
    existing_events = set(rasaero_table["Flight Event"].astype(str)) if not rasaero_table.empty else set()

    if "max accel" not in existing_events:
        max_accel_index = rasaero_df[columns["accel"]].idxmax()
        row = rasaero_df.loc[max_accel_index]

        max_accel_row = make_rasaero_output_row(
            row=row,
            columns=columns,
            event_name="max accel"
        )

        rasaero_table = pd.concat(
            [rasaero_table, pd.DataFrame([max_accel_row])],
            ignore_index=True
        )

    return rasaero_table


def get_openrocket_columns(openrocket_df):
    return {
        "time": find_column(openrocket_df, ["Time (s)"]),
        "mach": find_column(openrocket_df, ["Mach number ()", "Mach number"]),
        "cd": find_column(openrocket_df, ["Drag coefficient ()", "Drag coefficient"]),
        "stability": find_column(openrocket_df, ["Stability margin calibers ()", "Stability margin calibers"]),
        "accel": find_column(openrocket_df, ["Total acceleration (m/s²)", "Total acceleration (m/s^2)"]),
        "velocity": find_column(openrocket_df, ["Total velocity (m/s)"]),
        "altitude": find_column(openrocket_df, ["Altitude (m)"]),
        "density": find_column(openrocket_df, ["Air density (g/cm³)", "Air density (g/cm^3)"]),
    }


def make_openrocket_output_row(row, columns, event_name):
    velocity_ms = row[columns["velocity"]]
    rho_kg_m3 = row[columns["density"]] * 1000

    dynamic_pressure_pa = 0.5 * rho_kg_m3 * velocity_ms**2

    return {
        "Flight Event": event_name,
        "Time (s)": row[columns["time"]],
        "Mach Number": row[columns["mach"]],
        "CD": row[columns["cd"]],
        "Stability (cal)": row[columns["stability"]],
        "Accel (m/s^2)": row[columns["accel"]],
        "Velocity (m/s)": velocity_ms,
        "Altitude (m)": row[columns["altitude"]],
        "Dynamic pressure (Pa)": dynamic_pressure_pa,
    }


def build_openrocket_event_table(openrocket_df, openrocket_events):
    columns = get_openrocket_columns(openrocket_df)

    event_mapping = {
        "IGNITION": "ignition",
        "LAUNCHROD": "off rail",
        "BURNOUT": "burnout",
        "APOGEE": "apogee",
        "GROUND_HIT": "landing",
    }

    output_rows = []

    for openrocket_event, final_event_name in event_mapping.items():
        if openrocket_event not in openrocket_events:
            continue

        event_time = openrocket_events[openrocket_event]
        row = get_nearest_row_by_time(openrocket_df, columns["time"], event_time)

        output_rows.append(
            make_openrocket_output_row(
                row=row,
                columns=columns,
                event_name=final_event_name
            )
        )

    openrocket_table = pd.DataFrame(output_rows)
    openrocket_table = add_calculated_openrocket_events(openrocket_table, openrocket_df, columns)

    return openrocket_table


def add_calculated_openrocket_events(openrocket_table, openrocket_df, columns):
    extra_rows = []

    max_accel_index = openrocket_df[columns["accel"]].idxmax()
    row = openrocket_df.loc[max_accel_index]

    extra_rows.append(
        make_openrocket_output_row(
            row=row,
            columns=columns,
            event_name="max accel"
        )
    )

    temp_df = openrocket_df.copy()

    temp_df["Dynamic pressure calculated"] = (
        0.5
        * temp_df[columns["density"]]
        * 1000
        * temp_df[columns["velocity"]] ** 2
    )

    max_q_index = temp_df["Dynamic pressure calculated"].idxmax()
    row = temp_df.loc[max_q_index]

    max_q_row = make_openrocket_output_row(
        row=row,
        columns=columns,
        event_name="max q"
    )

    max_q_row["Dynamic pressure (Pa)"] = row["Dynamic pressure calculated"]

    extra_rows.append(max_q_row)

    return pd.concat(
        [openrocket_table, pd.DataFrame(extra_rows)],
        ignore_index=True
    )


def average_event_tables(rasaero_table, openrocket_table):
    numeric_columns = [
        "Time (s)",
        "Mach Number",
        "CD",
        "Stability (cal)",
        "Accel (m/s^2)",
        "Velocity (m/s)",
        "Altitude (m)",
        "Dynamic pressure (Pa)",
    ]

    merged = pd.merge(
        rasaero_table,
        openrocket_table,
        on="Flight Event",
        suffixes=("_RASAero", "_OpenRocket"),
        how="inner",
    )

    output_rows = []

    for _, row in merged.iterrows():
        averaged_row = {
            "Flight Event": row["Flight Event"]
        }

        for column in numeric_columns:
            rasaero_value = row[column + "_RASAero"]
            openrocket_value = row[column + "_OpenRocket"]

            averaged_row[column] = (rasaero_value + openrocket_value) / 2

        output_rows.append(averaged_row)

    return pd.DataFrame(output_rows)


def sort_events(averaged_table):
    event_order = [
        "ignition",
        "off rail",
        "max accel",
        "max q",
        "burnout",
        "apogee",
        "drogue",
        "main release",
        "landing",
    ]

    order_map = {event: index for index, event in enumerate(event_order)}

    averaged_table["_order"] = averaged_table["Flight Event"].map(order_map).fillna(999)
    averaged_table = averaged_table.sort_values("_order")
    averaged_table = averaged_table.drop(columns=["_order"])

    return averaged_table


def process_openrocket_csv(
    openrocket_file=None,
    output_file="processed_openrocket_data.csv",
    events_output_file="openrocket_events.csv",
):
    if openrocket_file is None:
        openrocket_file = find_csv_in_folders(DEFAULT_OPENROCKET_FOLDERS)

    print(f"Loaded OpenRocket file: {openrocket_file}")
    openrocket_df, openrocket_events = read_openrocket_raw(openrocket_file)
    columns = get_openrocket_columns(openrocket_df)

    processed_df = openrocket_df.copy()
    processed_df["Dynamic pressure (Pa)"] = (
        0.5
        * processed_df[columns["density"]]
        * 1000
        * processed_df[columns["velocity"]] ** 2
    )

    events_series = pd.Series("", index=processed_df.index, dtype="object")
    event_mapping = {
        "IGNITION": "ignition",
        "LAUNCHROD": "off rail",
        "BURNOUT": "burnout",
        "APOGEE": "apogee",
        "GROUND_HIT": "landing",
    }

    for openrocket_event, final_event_name in event_mapping.items():
        if openrocket_event in openrocket_events:
            event_time = openrocket_events[openrocket_event]
            idx = (processed_df[columns["time"]] - event_time).abs().idxmin()
            events_series.loc[idx] = final_event_name

    max_accel_idx = processed_df[columns["accel"]].idxmax()
    events_series.loc[max_accel_idx] = "max accel"

    max_q_idx = processed_df["Dynamic pressure (Pa)"].idxmax()
    events_series.loc[max_q_idx] = "max q"

    processed_df.insert(0, "Flight event", events_series)
    processed_df.to_csv(output_file, index=False)
    print(f"Saved processed OpenRocket time-series to: {output_file}")

    event_table = build_openrocket_event_table(openrocket_df, openrocket_events)
    event_table = sort_events(event_table).round(2)
    event_table.to_csv(events_output_file, index=False)
    print(f"Saved OpenRocket flight events summary to: {events_output_file}")
    print(event_table)

    return processed_df, event_table


def create_average_csv(
    rasaero_file="processed_flight_data.csv",
    openrocket_file=None,
    output_file="averaged_output.csv",
):
    if openrocket_file is None:
        openrocket_file = find_csv_in_folders(DEFAULT_OPENROCKET_FOLDERS)

    print("Reading processed RasAero file...")
    rasaero_df = read_rasaero_processed(rasaero_file)

    print("Reading raw OpenRocket file...")
    openrocket_df, openrocket_events = read_openrocket_raw(openrocket_file)

    print("Building RasAero event table...")
    rasaero_table = build_rasaero_event_table(rasaero_df)

    print("Building OpenRocket event table...")
    openrocket_table = build_openrocket_event_table(openrocket_df, openrocket_events)

    print("Averaging matching events...")
    averaged_table = average_event_tables(rasaero_table, openrocket_table)

    if averaged_table.empty:
        raise ValueError(
            "No matching flight events were found between RasAero and OpenRocket. "
            "Check the event names in both files."
        )

    averaged_table = sort_events(averaged_table)
    averaged_table = averaged_table.round(2)

    averaged_table.to_csv(output_file, index=False)

    print("Average CSV created successfully.")
    print(f"Saved as: {output_file}")
    print(averaged_table)

    return averaged_table


if __name__ == "__main__":
    create_average_csv(
        rasaero_file="processed_flight_data.csv",
        openrocket_file=os.path.join("OpenRocket-raw", "unaltered.csv"),
        output_file="averaged_output.csv",
    )