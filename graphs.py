"""
DataForge Graphing Module
=========================

All graphs for DataForge live in this file.

Adding a new graph
------------------
Write a function and decorate it with ``@register_graph(...)``. It will
automatically appear in the CLI menu (both ``main.py`` and ``graphs.py``).

Example::

    @register_graph(
        key="stability_vs_mach",
        name="Stability Margin vs Mach Number",
        description="Plots stability margin (cal) against Mach number.",
        sources=("rasaero", "openrocket"),
    )
    def plot_stability_vs_mach(
        file_path=None,
        source="rasaero",
        output_dir=DEFAULT_OUTPUT_DIR,
        show=False,
    ):
        plt = _get_pyplot()
        df, label = load_source_dataframe(source=source, file_path=file_path)
        x_col = find_column(df, ["Mach Number", "Mach number ()", "Mach"])
        y_col = find_column(df, ["Stability Margin (cal)", "Stability margin calibers ()", "Stability (cal)"])

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(df[x_col], df[y_col], linewidth=2)
        ax.set_title(f"Stability Margin vs Mach ({label})")
        ax.set_xlabel("Mach Number")
        ax.set_ylabel("Stability Margin (cal)")
        ax.grid(True, alpha=0.3)

        return save_figure(fig, f"stability_vs_mach_{source}.png", output_dir=output_dir, show=show)
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple
import os


DEFAULT_OUTPUT_DIR = "graphs"

# Default paths for the CSV files produced by DataForge parsers.
OUTPUT_FILES: Dict[str, str] = {
    "rasaero": "processed_flight_data.csv",
    "openrocket": "processed_openrocket_data.csv",
    "openrocket_events": "openrocket_events.csv",
    "averaged": "averaged_output.csv",
}

SOURCE_LABELS: Dict[str, str] = {
    "rasaero": "RasAero",
    "openrocket": "OpenRocket",
    "openrocket_events": "OpenRocket Events",
    "averaged": "Averaged (RasAero + OpenRocket)",
    "both": "RasAero vs OpenRocket",
}


@dataclass(frozen=True)
class GraphSpec:
    key: str
    name: str
    description: str
    sources: Tuple[str, ...]
    func: Callable


GRAPH_REGISTRY: Dict[str, GraphSpec] = {}


def register_graph(
    key: str,
    name: str,
    description: str,
    sources: Tuple[str, ...] = ("rasaero", "openrocket"),
):
    """Decorator that registers a plotting function in the DataForge graph registry."""

    def decorator(func: Callable) -> Callable:
        GRAPH_REGISTRY[key] = GraphSpec(
            key=key,
            name=name,
            description=description,
            sources=tuple(sources),
            func=func,
        )
        return func

    return decorator


def list_graphs() -> List[GraphSpec]:
    """Returns all registered graphs in registration order."""
    return list(GRAPH_REGISTRY.values())


# ---------------------------------------------------------------------------
# Shared Helpers (Data Loading, Column Matching, Styling, Saving)
# ---------------------------------------------------------------------------

def _get_pandas():
    try:
        import pandas as pd
        return pd
    except ImportError as exc:
        raise ImportError(
            "pandas is required to load CSV data. Run: pip install -r requirements.txt"
        ) from exc


def _get_pyplot():
    try:
        import matplotlib.pyplot as plt
        return plt
    except ImportError as exc:
        raise ImportError(
            "matplotlib is required to generate graphs. Run: pip install -r requirements.txt"
        ) from exc


def _normalize(text: str) -> str:
    return (
        str(text)
        .replace("\ufeff", "")
        .replace("\u200b", "")
        .replace("\u00a0", " ")
        .strip()
        .lower()
    )


def find_column(df, candidates: List[str]) -> str:
    """Finds the first matching column in a DataFrame (case- and whitespace-insensitive)."""
    normalized_map = {_normalize(col): col for col in df.columns}
    for candidate in candidates:
        match = normalized_map.get(_normalize(candidate))
        if match is not None:
            return match

    available = ", ".join(str(col) for col in df.columns)
    raise ValueError(
        f"Could not find any of columns {candidates}.\nAvailable columns: {available}"
    )


def load_csv(file_path: str):
    """Loads a CSV file into a pandas DataFrame."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"Data file not found: {file_path}. "
            "Run the corresponding parser from the main menu first."
        )
    pd = _get_pandas()
    return pd.read_csv(file_path)


def resolve_source_path(source: str, file_path: Optional[str] = None) -> str:
    """Resolves a source key (e.g. 'rasaero') or explicit path to a CSV path."""
    if file_path:
        return file_path
    if source not in OUTPUT_FILES:
        raise ValueError(
            f"Unknown data source '{source}'. Expected one of: {', '.join(OUTPUT_FILES)}"
        )
    return OUTPUT_FILES[source]


def load_source_dataframe(source: str = "rasaero", file_path: Optional[str] = None):
    """Loads a dataset for the given source key or custom file path and returns (df, label)."""
    resolved_path = resolve_source_path(source, file_path)
    df = load_csv(resolved_path)
    label = SOURCE_LABELS.get(source, Path(resolved_path).stem)
    return df, label


def annotate_flight_events(ax, df, x_col: str, y_col: str):
    """Marks non-empty Flight event rows on a time-series plot if the column exists."""
    try:
        event_col = find_column(df, ["Flight event", "Flight Event"])
    except ValueError:
        return

    event_rows = df[df[event_col].notna()].copy()
    event_rows = event_rows[event_rows[event_col].astype(str).str.strip() != ""]

    for _, row in event_rows.iterrows():
        x_val = row[x_col]
        y_val = row[y_col]
        event_name = str(row[event_col]).strip()
        ax.scatter([x_val], [y_val], zorder=5, s=36)
        ax.annotate(
            event_name,
            xy=(x_val, y_val),
            xytext=(5, 6),
            textcoords="offset points",
            fontsize=8,
        )


def save_figure(
    fig,
    filename: str,
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
) -> str:
    """Saves a matplotlib figure to disk (and optionally displays it), then closes it."""
    plt = _get_pyplot()
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / filename

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)

    if show:
        plt.show()

    plt.close(fig)
    return str(out_path)


# ---------------------------------------------------------------------------
# Registered Graphs
# ---------------------------------------------------------------------------

@register_graph(
    key="altitude_vs_time",
    name="Altitude vs Time",
    description="Plots altitude (m) over flight time (s) with flight event markers.",
    sources=("rasaero", "openrocket"),
)
def plot_altitude_vs_time(
    file_path: Optional[str] = None,
    source: str = "rasaero",
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
) -> str:
    plt = _get_pyplot()
    df, label = load_source_dataframe(source=source, file_path=file_path)

    time_col = find_column(df, ["Time (s)", "Time (sec)"])
    alt_col = find_column(df, ["Altitude (m)"])

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df[time_col], df[alt_col], linewidth=2, label=label)
    annotate_flight_events(ax, df, time_col, alt_col)

    ax.set_title(f"Altitude vs Time ({label})")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Altitude (m)")
    ax.grid(True, alpha=0.3)
    ax.legend()

    return save_figure(fig, f"altitude_vs_time_{source}.png", output_dir=output_dir, show=show)


@register_graph(
    key="velocity_vs_time",
    name="Velocity vs Time",
    description="Plots velocity (m/s) over flight time (s).",
    sources=("rasaero", "openrocket"),
)
def plot_velocity_vs_time(
    file_path: Optional[str] = None,
    source: str = "rasaero",
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
) -> str:
    plt = _get_pyplot()
    df, label = load_source_dataframe(source=source, file_path=file_path)

    time_col = find_column(df, ["Time (s)", "Time (sec)"])
    try:
        vel_col = find_column(df, ["Velocity (m/s)", "Total velocity (m/s)"])
        velocity = df[vel_col]
    except ValueError:
        vel_col = find_column(df, ["Velocity (ft/sec)"])
        velocity = df[vel_col] * 0.3048

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df[time_col], velocity, linewidth=2, color="tab:orange", label=label)

    ax.set_title(f"Velocity vs Time ({label})")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Velocity (m/s)")
    ax.grid(True, alpha=0.3)
    ax.legend()

    return save_figure(fig, f"velocity_vs_time_{source}.png", output_dir=output_dir, show=show)


@register_graph(
    key="mach_vs_time",
    name="Mach Number vs Time",
    description="Plots Mach number over flight time (s).",
    sources=("rasaero", "openrocket"),
)
def plot_mach_vs_time(
    file_path: Optional[str] = None,
    source: str = "rasaero",
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
) -> str:
    plt = _get_pyplot()
    df, label = load_source_dataframe(source=source, file_path=file_path)

    time_col = find_column(df, ["Time (s)", "Time (sec)"])
    mach_col = find_column(df, ["Mach Number", "Mach number ()", "Mach"])

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df[time_col], df[mach_col], linewidth=2, color="tab:green", label=label)

    ax.set_title(f"Mach Number vs Time ({label})")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Mach Number")
    ax.grid(True, alpha=0.3)
    ax.legend()

    return save_figure(fig, f"mach_vs_time_{source}.png", output_dir=output_dir, show=show)


@register_graph(
    key="dynamic_pressure_vs_time",
    name="Dynamic Pressure (q) vs Time",
    description="Plots dynamic pressure (Pa) over flight time (s).",
    sources=("rasaero", "openrocket"),
)
def plot_dynamic_pressure_vs_time(
    file_path: Optional[str] = None,
    source: str = "rasaero",
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
) -> str:
    plt = _get_pyplot()
    df, label = load_source_dataframe(source=source, file_path=file_path)

    time_col = find_column(df, ["Time (s)", "Time (sec)"])
    try:
        q_col = find_column(df, ["Dynamic pressure (Pa)"])
        q_vals = df[q_col]
    except ValueError:
        rho_col = find_column(df, ["rho NASA"])
        vel_col = find_column(df, ["Velocity (ft/sec)"])
        q_vals = 0.5 * df[rho_col] * ((df[vel_col] * 0.3048) ** 2)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df[time_col], q_vals, linewidth=2, color="tab:red", label=label)

    ax.set_title(f"Dynamic Pressure vs Time ({label})")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Dynamic Pressure (Pa)")
    ax.grid(True, alpha=0.3)
    ax.legend()

    return save_figure(
        fig,
        f"dynamic_pressure_vs_time_{source}.png",
        output_dir=output_dir,
        show=show,
    )


@register_graph(
    key="averaged_events_summary",
    name="Flight Events Summary",
    description="Bar charts of Altitude, Velocity, Mach, and Dynamic Pressure across flight events.",
    sources=("averaged", "openrocket_events"),
)
def plot_events_summary(
    file_path: Optional[str] = None,
    source: str = "averaged",
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
) -> str:
    plt = _get_pyplot()
    df, label = load_source_dataframe(source=source, file_path=file_path)

    event_col = find_column(df, ["Flight Event", "Flight event"])
    metrics = [
        ("Altitude (m)", "Altitude (m)"),
        ("Velocity (m/s)", "Velocity (m/s)"),
        ("Mach Number", "Mach Number"),
        ("Dynamic pressure (Pa)", "Dynamic Pressure (Pa)"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    events = df[event_col].astype(str)

    for ax, (col_name, title) in zip(axes.flat, metrics):
        actual_col = find_column(df, [col_name])
        ax.bar(events, df[actual_col])
        ax.set_title(title)
        ax.tick_params(axis="x", rotation=30)
        ax.grid(True, axis="y", alpha=0.3)

    fig.suptitle(f"Flight Events Summary ({label})", fontsize=13)
    return save_figure(fig, f"events_summary_{source}.png", output_dir=output_dir, show=show)


@register_graph(
    key="compare_altitude_vs_time",
    name="Compare Altitude vs Time (RasAero vs OpenRocket)",
    description="Overlays RasAero and OpenRocket altitude curves on the same axes.",
    sources=("both",),
)
def plot_compare_altitude_vs_time(
    rasaero_file: Optional[str] = None,
    openrocket_file: Optional[str] = None,
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
    **kwargs,
) -> str:
    plt = _get_pyplot()
    ras_df, _ = load_source_dataframe(source="rasaero", file_path=rasaero_file)
    or_df, _ = load_source_dataframe(source="openrocket", file_path=openrocket_file)

    ras_t = find_column(ras_df, ["Time (s)", "Time (sec)"])
    ras_alt = find_column(ras_df, ["Altitude (m)"])

    or_t = find_column(or_df, ["Time (s)", "Time (sec)"])
    or_alt = find_column(or_df, ["Altitude (m)"])

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(ras_df[ras_t], ras_df[ras_alt], linewidth=2, label="RasAero")
    ax.plot(or_df[or_t], or_df[or_alt], linewidth=2, linestyle="--", label="OpenRocket")

    ax.set_title("Altitude vs Time: RasAero vs OpenRocket")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Altitude (m)")
    ax.grid(True, alpha=0.3)
    ax.legend()

    return save_figure(fig, "compare_altitude_vs_time.png", output_dir=output_dir, show=show)


# ---------------------------------------------------------------------------
# Programmatic API & Interactive Submenu
# ---------------------------------------------------------------------------

def generate_graph(
    key: str,
    file_path: Optional[str] = None,
    source: Optional[str] = None,
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
    **kwargs,
) -> str:
    """Generates a single registered graph by key and returns the saved image path."""
    if key not in GRAPH_REGISTRY:
        available = ", ".join(GRAPH_REGISTRY.keys())
        raise KeyError(f"Unknown graph '{key}'. Available graphs: {available}")

    spec = GRAPH_REGISTRY[key]
    if "both" in spec.sources:
        return spec.func(output_dir=output_dir, show=show, **kwargs)

    chosen_source = source or spec.sources[0]
    return spec.func(
        file_path=file_path,
        source=chosen_source,
        output_dir=output_dir,
        show=show,
        **kwargs,
    )


def generate_all_available_graphs(
    output_dir: str = DEFAULT_OUTPUT_DIR,
    show: bool = False,
) -> List[str]:
    """Generates every registered graph for which the required outputted CSVs exist."""
    saved_paths: List[str] = []

    for spec in list_graphs():
        if "both" in spec.sources:
            if os.path.exists(OUTPUT_FILES["rasaero"]) and os.path.exists(OUTPUT_FILES["openrocket"]):
                path = generate_graph(spec.key, output_dir=output_dir, show=show)
                saved_paths.append(path)
            continue

        for src in spec.sources:
            if os.path.exists(OUTPUT_FILES[src]):
                path = generate_graph(spec.key, source=src, output_dir=output_dir, show=show)
                saved_paths.append(path)

    return saved_paths


def _choose_source_for_graph(spec: GraphSpec) -> Tuple[Optional[str], Optional[str]]:
    """Prompts the user to pick a dataset source (or custom CSV path) for a graph."""
    if "both" in spec.sources:
        return "both", None

    if len(spec.sources) == 1:
        src = spec.sources[0]
        default_path = OUTPUT_FILES[src]
        custom = input(f"CSV file path [Enter for {default_path}]: ").strip()
        return src, custom or None

    print("\nSelect data source:")
    for idx, src in enumerate(spec.sources, start=1):
        path = OUTPUT_FILES[src]
        status = "found" if os.path.exists(path) else "not generated yet"
        print(f"  {idx}. {SOURCE_LABELS.get(src, src)} ({path} - {status})")
    print(f"  {len(spec.sources) + 1}. Custom CSV file path")

    while True:
        choice = input("Choose source: ").strip()
        if choice.isdigit():
            num = int(choice)
            if 1 <= num <= len(spec.sources):
                return spec.sources[num - 1], None
            if num == len(spec.sources) + 1:
                custom_path = input("Enter CSV file path: ").strip()
                if custom_path:
                    return spec.sources[0], custom_path
        print("Invalid choice. Please try again.")


def run_graph_menu(output_dir: str = DEFAULT_OUTPUT_DIR):
    """Interactive CLI submenu for generating graphs from DataForge outputs."""
    while True:
        graphs = list_graphs()
        print("\n========================================")
        print("            DataForge Graphs")
        print("========================================")
        for idx, spec in enumerate(graphs, start=1):
            print(f"{idx}. {spec.name}")
            print(f"   {spec.description}")
        all_option = len(graphs) + 1
        print(f"{all_option}. Generate ALL available graphs")
        print("0. Back")
        print("========================================")

        choice = input("Select an option: ").strip()

        if choice == "0":
            return

        if choice == str(all_option):
            try:
                saved = generate_all_available_graphs(output_dir=output_dir, show=False)
                if not saved:
                    print("\nNo outputted CSV files found yet. Parse a simulation file first.")
                else:
                    print(f"\nGenerated {len(saved)} graph(s):")
                    for path in saved:
                        print(f"  - {path}")
            except (FileNotFoundError, ValueError, ImportError) as exc:
                print(f"\nError: {exc}")
            continue

        if choice.isdigit() and 1 <= int(choice) <= len(graphs):
            spec = graphs[int(choice) - 1]
            source, custom_path = _choose_source_for_graph(spec)
            show_choice = input("Display graph window interactively? (y/N): ").strip().lower()
            show = show_choice == "y"

            try:
                saved_path = generate_graph(
                    spec.key,
                    file_path=custom_path,
                    source=source,
                    output_dir=output_dir,
                    show=show,
                )
                print(f"\nGraph saved to: {saved_path}")
            except (FileNotFoundError, ValueError, ImportError) as exc:
                print(f"\nError: {exc}")
            continue

        print("Invalid option. Please choose a number from the menu.")


if __name__ == "__main__":
    try:
        run_graph_menu()
    except KeyboardInterrupt:
        print("\nExiting DataForge Graphs.")
