# DataForge

Aggregation and visualization tool for **RasAero** and **OpenRocket** rocket simulation outputs.

DataForge parses simulation CSV files from RasAero, OpenRocket, or both, extracts key flight events, converts measurements into SI units, computes an averaged flight performance table, and generates plots from the outputted data.

---

## Requirements

- Python 3.10 or newer
- Git
- RasAero and/or OpenRocket simulation output CSV files

Check your Python version:

```bash
python --version
```

---

## Installation

### 1. Create and Activate a Virtual Environment

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```cmd
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Project Structure

```text
DataForge/
├── main.py                         # Interactive CLI menu entry point
├── RasAgrr.py                      # RasAero parser & NASA atmosphere calculations
├── RasOpenAvg.py                   # OpenRocket parser & RasAero/OpenRocket averaging
├── graphs.py                       # Extensible graphing module & graph CLI submenu
├── file_utils.py                   # Case-insensitive CSV auto-detection helpers
├── requirements.txt
├── graphs/                         # Generated graph PNGs are saved here
└── Resources/
    ├── RasAero-raw/                # Put raw RasAero CSV file here
    ├── RasAero-coefficient/        # Put RasAero coefficient CSV file here
    ├── OpenRocket-raw/             # Put raw OpenRocket CSV file here
    └── OpenRocket-coefficient/     # Put OpenRocket coefficient CSV file here
```

---

## How to Use DataForge

### Step 1: Place Your Files in the Respective Folders

Before running the application, put your raw simulation CSV files into their matching folders inside `Resources/`:

| Simulation Tool | Folder |
|---|---|
| RasAero raw simulation CSV | `Resources/RasAero-raw/` |
| RasAero coefficient CSV | `Resources/RasAero-coefficient/` |
| OpenRocket raw simulation CSV | `Resources/OpenRocket-raw/` |
| OpenRocket coefficient CSV | `Resources/OpenRocket-coefficient/` |

**File names do not matter** — DataForge automatically detects the CSV file inside each folder (both `.csv` and `.CSV` extensions are supported). You can also enter a custom file path manually when prompted in the CLI.

### Step 2: Launch the CLI Menu

```bash
python main.py
```

You will see the interactive menu:

```text
========================================
           DataForge CLI Menu
========================================
1. Parse RasAero file only
2. Parse OpenRocket file only
3. Parse both & average (RasAero + OpenRocket)
4. Generate graphs
5. Exit
========================================
```

---

## Menu Features

### 1. Parse RasAero file only
- Auto-detects the CSV in `Resources/RasAero-raw/` (press **Enter**) or accepts a custom file path.
- Converts altitude to meters, computes velocity in m/s, calculates NASA standard atmosphere values (`Temp NASA`, `P NASA`, `rho NASA`) and dynamic pressure (`Dynamic pressure (Pa)`), and labels flight events.
- **Output:** `processed_flight_data.csv`

### 2. Parse OpenRocket file only
- Auto-detects the CSV in `Resources/OpenRocket-raw/` (press **Enter**) or accepts a custom file path.
- Strips OpenRocket `#` metadata comments, extracts logged flight events plus calculated `max accel` and `max q`, and computes dynamic pressure.
- **Outputs:**
  - `processed_openrocket_data.csv` — cleaned full time-series data with `Flight event` and `Dynamic pressure (Pa)`
  - `openrocket_events.csv` — standardized flight events summary table in SI units

### 3. Parse both & average (RasAero + OpenRocket)
- Prompts for both RasAero and OpenRocket files (press **Enter** on each to auto-detect from `Resources/`).
- Processes both simulations, matches shared flight events, averages all numeric metrics in SI units, and sorts events chronologically.
- **Outputs:**
  - `processed_flight_data.csv`
  - `processed_openrocket_data.csv`
  - `openrocket_events.csv`
  - `averaged_output.csv`

### 4. Generate graphs
- Opens the **DataForge Graphs** submenu powered by `graphs.py` (you can also launch this directly with `python graphs.py`).
- Lets you plot from any outputted CSV (`processed_flight_data.csv`, `processed_openrocket_data.csv`, `openrocket_events.csv`, `averaged_output.csv`, or a custom CSV path).
- Lets you generate a single graph or **Generate ALL available graphs** for the CSV outputs currently on disk.
- Saves plots as PNG files into the `graphs/` folder, with an option to display them interactively in a window.

### 5. Exit
- Closes the application cleanly.

---

## Supported Flight Events

| Flight Event | Description |
|---|---|
| `ignition` | Motor ignition |
| `off rail` | Rocket clears the launch rail |
| `max accel` | Maximum acceleration |
| `max q` | Maximum dynamic pressure |
| `burnout` | Motor burnout |
| `apogee` | Maximum altitude |
| `drogue` | Drogue deployment (RasAero) |
| `landing` | Ground impact (OpenRocket) |

---

## Graphs & Adding Custom Graphs

All plotting code lives in **`graphs.py`**. Built-in graphs include:

1. **Altitude vs Time** (with flight event markers)
2. **Velocity vs Time**
3. **Mach Number vs Time**
4. **Dynamic Pressure (q) vs Time**
5. **Flight Events Summary** (bar charts of Altitude, Velocity, Mach, and Dynamic Pressure)
6. **Compare Altitude vs Time (RasAero vs OpenRocket)** (overlay comparison)

### Adding a New Graph

To add a new plot in the future, open `graphs.py` and define a function decorated with `@register_graph(...)`. It will **automatically appear in the CLI menu** with no changes needed in `main.py`:

```python
@register_graph(
    key="cd_vs_mach",
    name="Drag Coefficient vs Mach Number",
    description="Plots CD against Mach number.",
    sources=("rasaero", "openrocket"),
)
def plot_cd_vs_mach(
    file_path=None,
    source="rasaero",
    output_dir=DEFAULT_OUTPUT_DIR,
    show=False,
):
    plt = _get_pyplot()
    df, label = load_source_dataframe(source=source, file_path=file_path)
    x_col = find_column(df, ["Mach Number", "Mach number ()", "Mach"])
    y_col = find_column(df, ["CD", "Drag coefficient ()", "Drag coefficient"])

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df[x_col], df[y_col], linewidth=2)
    ax.set_title(f"Drag Coefficient vs Mach ({label})")
    ax.set_xlabel("Mach Number")
    ax.set_ylabel("CD")
    ax.grid(True, alpha=0.3)

    return save_figure(fig, f"cd_vs_mach_{source}.png", output_dir=output_dir, show=show)
```

---

## Troubleshooting

### `No CSV file found in any of: Resources/...`
- Confirm you placed your `.csv` / `.CSV` file inside the matching subfolder under `Resources/` (e.g. `Resources/RasAero-raw/` or `Resources/OpenRocket-raw/`), or paste the file path when prompted.

### `No matching flight events were found between RasAero and OpenRocket`
- Ensure both simulation exports contain overlapping flight events (e.g. ignition, burnout, apogee) and are properly formatted raw exports.

### `ModuleNotFoundError` / `ImportError` for `pandas` or `matplotlib`
- Activate your virtual environment and run `pip install -r requirements.txt`.

---

## License

This project is intended for educational and engineering analysis purposes.
