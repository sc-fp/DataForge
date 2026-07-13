import os

from RasAgrr import process_csv
from RasOpenAvg import create_average_csv


def main():
    processed_rasaero_file = "processed_flight_data.csv"

    openrocket_raw_file = os.path.join(
        "Ressources",
        "OpenRocket-raw",
        "AstraeusI_OR_MAX_(1s-28ft) (UNALTERED OPENROCKET).csv"
    )

    averaged_output_file = "averaged_output.csv"

    print("Starting DataForge...")
    print()

    print("Step 1: Processing RasAero file...")
    process_csv()



    if not os.path.exists(processed_rasaero_file):
        raise FileNotFoundError(
            f"Processed RasAero file was not created: {processed_rasaero_file}"
        )
    
    print("Current working directory:", os.getcwd())
    print("Looking for:", openrocket_raw_file)
    print("Files inside Ressources:", os.listdir("Ressources"))

    if not os.path.exists(openrocket_raw_file):
        raise FileNotFoundError(
            f"OpenRocket raw file was not found: {openrocket_raw_file}"
        )

    print()
    print("Step 2: Creating averaged CSV...")

    create_average_csv(
        rasaero_file=processed_rasaero_file,
        openrocket_file=openrocket_raw_file,
        output_file=averaged_output_file
    )

    print()
    print("DataForge completed successfully.")
    print(f"Final output file: {averaged_output_file}")


if __name__ == "__main__":
    main()