
import os

def load_medicines(filename):
    """
    Reads the medicine inventory from a text file.

    Each line format:
        name, brand, quantity, rate_per_tablet, rate_per_strip, tablets_per_strip

    Returns:
        list[dict]: Parsed medicine records, or empty list on failure.
    """
    medicines = []

    if not os.path.exists(filename):
        print(f"[ERROR] Inventory file '{filename}' not found.")
        print("        Please create the file and restart the program.")
        return medicines

    try:
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if line == "":
                    continue

                parts = line.split(",")
                if len(parts) != 6:
                    print(f"[WARNING] Skipping malformed line: {line}")
                    continue

                medicine = {
                    "name":              parts[0].strip(),
                    "brand":             parts[1].strip(),
                    "quantity":          int(parts[2].strip()),
                    "rate_per_tablet":   float(parts[3].strip()),
                    "rate_per_strip":    float(parts[4].strip()),
                    "tablets_per_strip": int(parts[5].strip()),
                }
                medicines.append(medicine)

        if len(medicines) == 0:
            print("[WARNING] Inventory file is empty. Please add medicines.")

    except ValueError as e:
        print(f"[ERROR] Could not parse inventory file: {e}")

    return medicines


def display_header(title):
    """Prints a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def display_medicines(medicines):
    """
    Displays all medicines in a formatted table.

    Shows: number, name, brand, stock (tablets), rate per tablet,
           rate per strip, tablets per strip.
    Highlights OUT-OF-STOCK and LOW-STOCK items.

    Args:
        medicines (list[dict]): Current inventory list.
    """
    display_header("MEDSTORE PVT. LTD. - MEDICINE INVENTORY")
    print(
        f"  {'No.':<5} {'Medicine Name':<25} {'Brand':<20} {'Stock(Tab)':<12}"
        f"{'Rate/Tab':<10} {'Rate/Strip':<12} {'Tab/Strip'}"
    )
    print("  " + "-" * 66)

    if len(medicines) == 0:
        print("  No medicines available in inventory.")
    else:
        for i, med in enumerate(medicines):
            stock_label = str(med["quantity"])
            if med["quantity"] == 0:
                stock_label = "OUT OF STOCK"

            print(
                f"  {i + 1:<5} {med['name']:<25} {med['brand']:<20} "
                f"{stock_label:<12} Rs.{med['rate_per_tablet']:<7.2f} "
                f"Rs.{med['rate_per_strip']:<9.2f} {med['tablets_per_strip']}"
            )

            # Low-stock alert: fewer than 2 full strips remaining
            threshold = med["tablets_per_strip"] * 2
            if 0 < med["quantity"] < threshold:
                print(
                    f"         ⚠️  LOW STOCK ALERT: Only {med['quantity']} "
                    f"tablets left (less than 2 strips)"
                )

    print("=" * 70)


def display_main_menu():
    """Prints the main menu options."""
    display_header("MAIN MENU")
    print("  1. View Medicine Inventory")
    print("  2. Sell Medicine (Generate Sales Invoice)")
    print("  3. Restock Medicine (Generate Purchase Note)")
    print("  4. Exit")
    print("=" * 70)
