from pathlib import Path


def find_csv(folder):
    """
    Returns the first CSV file found in the given folder.
    Raises FileNotFoundError if the folder contains no CSV files.
    """
    folder = Path(folder)

    csv_file = next(folder.glob("*.csv"), None)

    if csv_file is None:
        raise FileNotFoundError(
            f"No CSV file found in {folder}"
        )

    return str(csv_file)