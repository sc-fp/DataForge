# DataForge

Aggregation tool for **RasAero** and **OpenRocket** simulation outputs.

DataForge processes simulation data from both programs, extracts important flight events, converts values into SI units, and generates an averaged performance report.

---

# Installation

## Requirements

Before installing DataForge, make sure you have:

- Python 3.10 or newer
- Git installed
- RasAero simulation output files
- OpenRocket simulation output files

Check your Python version:

```
python --version
```

---

# Create Python Virtual Environment

Create and start your Python virtual environment depending on which terminal you are using.

## Cmd

```
python -m venv venv
venv\Scripts\activate
```

## Powershell

```
python -m venv venv
venv\Scripts\Activate.ps1
```

## Linux / macOS

```
python3 -m venv venv
source venv/bin/activate
```

---

# Install Requirements

Install the required Python packages:

```
pip install -r requirements.txt
```

---

# Project Structure

The project should be organized as follows:

```
DataForge/
│
├── main.py
├── RasAgrr.py
├── RasOpenAvg.py
├── file_utils.py
├── requirements.txt
│
└── Ressources/
    │
    ├── RasAero-raw/
    │   └── RASAero raw CSV
    │
    ├── RasAero-coefficient/
    │   └── RASAero coefficient CSV
    │
    ├── OpenRocket-raw/
    │   └── OpenRocket raw CSV
    │
    └── OpenRocket-coefficient/
        └── OpenRocket coefficient CSV
```

---

# Using DataForge

DataForge automatically searches for CSV files inside the `Ressources` folders.

**File names do not matter.**

For example:

```
Ressources/OpenRocket-raw/
    Astraeus_OR_MAX.csv
```

will be automatically detected without needing to rename it.

---

# Running DataForge

Place your simulation CSV files into the correct folders:

```
Ressources/
│
├── RasAero-raw/
├── RasAero-coefficient/
├── OpenRocket-raw/
└── OpenRocket-coefficient/
```

Then run:

```
python main.py
```

The program will automatically:

1. Find the required CSV files
2. Process the RasAero simulation
3. Process the OpenRocket simulation
4. Match flight events
5. Average the results
6. Generate the final CSV output

---

# Output Files

After running successfully, DataForge creates:

## Processed RasAero Data

```
processed_flight_data.csv
```

Contains:

- Cleaned RasAero data
- Converted units
- Extracted flight events
- Calculated dynamic pressure

---

## Averaged Results

```
averaged_output.csv
```

Contains the averaged values between RasAero and OpenRocket.

Example events:

| Flight Event | Description |
|---|---|
| ignition | Motor ignition |
| off rail | Rocket leaves launch rail |
| burnout | Motor burnout |
| max accel | Maximum acceleration |
| max q | Maximum dynamic pressure |
| apogee | Maximum altitude |
| landing | Ground impact |

---

# Features

# RasAero

DataForge processes raw RasAero output files.

## Supported Input

Place your RasAero raw output CSV into:

```
Ressources/RasAero-raw/
```

Place your coefficient file into:

```
Ressources/RasAero-coefficient/
```

No renaming is required.

---

## Currently Supported Flight Events

- Max Q
- Apogee
- Drogue
- Ignition
- Burnout
- Off rail
- Maximum acceleration

---

# OpenRocket

DataForge also processes OpenRocket simulation outputs.

## Supported Input

Place your OpenRocket raw output CSV into:

```
Ressources/OpenRocket-raw/
```

Place your coefficient file into:

```
Ressources/OpenRocket-coefficient/
```

No filename modification is required.

---

## Currently Supported Flight Events

- Ignition
- Off rail
- Burnout
- Apogee
- Landing
- Maximum acceleration
- Maximum dynamic pressure

---

# Troubleshooting

## No CSV file found

Example:

```
FileNotFoundError:
No CSV file found in Ressources/OpenRocket-raw
```

Check that:

- The folder exists
- A CSV file is inside the folder
- The file extension is `.csv`

---

## No matching flight events

Example:

```
ValueError:
No matching flight events were found between RasAero and OpenRocket.
```

Check that:

- Both simulations contain compatible flight events
- The correct simulation files are being used
- Event names are correctly exported

---

# Development

## main.py

Controls the complete workflow:

- Finds simulation files
- Runs RasAero processing
- Runs OpenRocket processing
- Creates final output

---

## RasAgrr.py

Responsible for:

- Reading RasAero data
- Cleaning columns
- Extracting events
- Unit conversion

---

## RasOpenAvg.py

Responsible for:

- Reading OpenRocket data
- Matching events
- Averaging simulation results
- Exporting final CSV

---

## file_utils.py

Handles automatic file detection.

Example:

```python
find_csv("Ressources/OpenRocket-raw")
```

returns the CSV file contained in that folder automatically.

---

# Future Improvements

Possible improvements:

- Support multiple CSV files per folder
- Add simulation selection options
- Generate plots
- Generate PDF reports
- Add graphical interface

---

# License

This project is intended for educational and engineering analysis purposes.

## OpenRocket
- Can obtain xyz from OpenRocket output CSV's

## Average of both tools
- Can create average CSV from both tools
