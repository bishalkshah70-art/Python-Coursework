
from read_operation  import load_medicines, display_main_menu, display_medicines
from write_operation import ensure_invoice_directory
from operation       import process_sale, process_restock


INVENTORY_FILE = "medicines.txt"


def main():
    print("\n" + "=" * 70)
    print("       Welcome to MEDSTORE PVT. LTD. Wholesale System")
    print("=" * 70)

    # Ensure the invoices folder exists before any transaction
    ensure_invoice_directory()

    # Load inventory; abort gracefully if the file is missing or empty
    medicines = load_medicines(INVENTORY_FILE)
    if len(medicines) == 0:
        return

    print(f"  Inventory loaded: {len(medicines)} medicine(s) found.")

    # Main loop ─ runs until the user chooses Exit (option 4)
    while True:
        display_main_menu()
        choice = input("  Enter your choice (1-4): ").strip()

        if choice == "1":
            display_medicines(medicines)

        elif choice == "2":
            process_sale(medicines, INVENTORY_FILE)

        elif choice == "3":
            process_restock(medicines, INVENTORY_FILE)

        elif choice == "4":
            print("\n  Thank you for using MedStore System. Goodbye!\n")
            break

        else:
            print("  [ERROR] Invalid choice. Please enter a number from 1 to 4.")

if __name__ == "__main__":
    main()
