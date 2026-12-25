import os

from graphs import run_graph_menu


PROCESSED_RASAERO_FILE = "processed_flight_data.csv"
PROCESSED_OPENROCKET_FILE = "processed_openrocket_data.csv"
OPENROCKET_EVENTS_FILE = "openrocket_events.csv"
AVERAGED_OUTPUT_FILE = "averaged_output.csv"


def _prompt_optional_path(label: str, default_hint: str):
    """Prompts for an optional CSV file path; returns None to auto-detect."""
    raw = input(f"{label} [Enter to auto-detect from {default_hint}]: ").strip()
    return raw if raw else None


def parse_rasaero_only():
    from RasAgrr import process_csv

    print("\n--- Parse RasAero Only ---")
    input_file = _prompt_optional_path("RasAero CSV path", "Resources/RasAero-raw")

    process_csv(input_file=input_file, output_file=PROCESSED_RASAERO_FILE)

    if not os.path.exists(PROCESSED_RASAERO_FILE):
        raise FileNotFoundError(f"{PROCESSED_RASAERO_FILE} was not created.")

    print(f"\nDone! RasAero output saved to: {PROCESSED_RASAERO_FILE}")


def parse_openrocket_only():
    from RasOpenAvg import process_openrocket_csv

    print("\n--- Parse OpenRocket Only ---")
    input_file = _prompt_optional_path("OpenRocket CSV path", "Resources/OpenRocket-raw")

    process_openrocket_csv(
        openrocket_file=input_file,
        output_file=PROCESSED_OPENROCKET_FILE,
        events_output_file=OPENROCKET_EVENTS_FILE,
    )

    print("\nDone! OpenRocket outputs saved to:")
    print(f"  - Time-series: {PROCESSED_OPENROCKET_FILE}")
    print(f"  - Flight events: {OPENROCKET_EVENTS_FILE}")


def parse_both_and_average():
    from RasAgrr import process_csv
    from RasOpenAvg import create_average_csv, process_openrocket_csv

    print("\n--- Parse Both & Average (RasAero + OpenRocket) ---")
    rasaero_input = _prompt_optional_path("RasAero CSV path", "Resources/RasAero-raw")
    openrocket_input = _prompt_optional_path("OpenRocket CSV path", "Resources/OpenRocket-raw")

    print("\nStep 1: Processing RasAero file...")
    process_csv(input_file=rasaero_input, output_file=PROCESSED_RASAERO_FILE)

    if not os.path.exists(PROCESSED_RASAERO_FILE):
        raise FileNotFoundError(f"{PROCESSED_RASAERO_FILE} was not created.")

    print("\nStep 2: Processing OpenRocket file...")
    process_openrocket_csv(
        openrocket_file=openrocket_input,
        output_file=PROCESSED_OPENROCKET_FILE,
        events_output_file=OPENROCKET_EVENTS_FILE,
    )

    print("\nStep 3: Averaging simulations...")
    create_average_csv(
        rasaero_file=PROCESSED_RASAERO_FILE,
        openrocket_file=openrocket_input,
        output_file=AVERAGED_OUTPUT_FILE,
    )

    print("\nDone! All outputs saved:")
    print(f"  - Processed RasAero:   {PROCESSED_RASAERO_FILE}")
    print(f"  - Processed OpenRocket: {PROCESSED_OPENROCKET_FILE}")
    print(f"  - OpenRocket Events:   {OPENROCKET_EVENTS_FILE}")
    print(f"  - Averaged Output:     {AVERAGED_OUTPUT_FILE}")


def print_main_menu():
    print("\n========================================")
    print("           DataForge CLI Menu")
    print("========================================")
    print("1. Parse RasAero file only")
    print("2. Parse OpenRocket file only")
    print("3. Parse both & average (RasAero + OpenRocket)")
    print("4. Generate graphs")
    print("5. Exit")
    print("========================================")


def main():
    print("Welcome to DataForge!")

    while True:
        print_main_menu()
        choice = input("Select an option (1-5): ").strip()

        try:
            if choice == "1":
                parse_rasaero_only()
            elif choice == "2":
                parse_openrocket_only()
            elif choice == "3":
                parse_both_and_average()
            elif choice == "4":
                run_graph_menu()
            elif choice == "5":
                print("Goodbye!")
                break
            else:
                print("Invalid selection. Please enter a number between 1 and 5.")
        except (FileNotFoundError, ValueError, KeyError, ImportError) as exc:
            print(f"\nError: {exc}")
        except KeyboardInterrupt:
            print("\nOperation cancelled. Returning to main menu.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting DataForge.")
