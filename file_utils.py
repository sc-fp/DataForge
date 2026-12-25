from pathlib import Path


def find_csv(folder):
    """
    Returns the first CSV file found in the given folder (case-insensitive).
    Raises FileNotFoundError if the folder does not exist or contains no CSV files.
    """
    folder = Path(folder)

    if not folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder}")

    csv_files = sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() == ".csv"
    )

    if not csv_files:
        raise FileNotFoundError(f"No CSV file found in {folder}")

    return str(csv_files[0])


def find_csv_in_folders(folders):
    """
    Searches a sequence of candidate folders in order and returns the first CSV found.
    Raises FileNotFoundError listing all searched folders if none contain a CSV.
    """
    for folder in folders:
        try:
            return find_csv(folder)
        except FileNotFoundError:
            continue

    searched = ", ".join(str(folder) for folder in folders)
    raise FileNotFoundError(f"No CSV file found in any of: {searched}")
