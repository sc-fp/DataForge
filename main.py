import os

from file_utils import find_csv
from RasAgrr import process_csv
from RasOpenAvg import create_average_csv


def main():

    processed_rasaero_file = "processed_flight_data.csv"
    averaged_output_file = "averaged_output.csv"

    print("Starting DataForge...\n")

    print("Step 1: Processing RasAero file...")

    # RasAgrr.py still handles finding its own files
    process_csv()

    if not os.path.exists(processed_rasaero_file):
        raise FileNotFoundError(
            f"{processed_rasaero_file} was not created."
        )

    print("\nStep 2: Averaging simulations...")

    create_average_csv(
        rasaero_file=processed_rasaero_file,
        openrocket_file=find_csv("Ressources/OpenRocket-raw"),
        output_file=averaged_output_file,
    )

    print("\nDataForge completed successfully.")
    print(f"Output saved as: {averaged_output_file}")


if __name__ == "__main__":
    main()