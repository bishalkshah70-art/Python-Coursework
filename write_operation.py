
import os
import datetime


INVOICE_DIR = "invoices"


def save_medicines(filename, medicines):
    """
    Writes the current medicines list back to the inventory file.

    Each line written as:
        name,brand,quantity,rate_per_tablet,rate_per_strip,tablets_per_strip

    Args:
        filename  (str):        Path to the inventory text file.
        medicines (list[dict]): Current in-memory inventory.
    """
    try:
        with open(filename, "w") as file:
            for med in medicines:
                line = (
                    f"{med['name']},{med['brand']},{med['quantity']},"
                    f"{med['rate_per_tablet']},{med['rate_per_strip']},"
                    f"{med['tablets_per_strip']}\n"
                )
                file.write(line)
    except IOError as e:
        print(f"[ERROR] Could not save inventory: {e}")


def ensure_invoice_directory():
    """Creates the invoices directory if it does not already exist."""
    if not os.path.exists(INVOICE_DIR):
        os.makedirs(INVOICE_DIR)


def generate_invoice_filename(prefix):
    """
    Generates a unique invoice filename using the current timestamp.

    Example output: invoices/SALE_20260507_143022.txt

    Args:
        prefix (str): 'SALE' or 'RESTOCK'.

    Returns:
        str: Full relative path to the new invoice file.
    """
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(INVOICE_DIR, f"{prefix}_{timestamp}.txt")


def write_invoice(filename, content):
    """
    Writes invoice content to a .txt file.

    Args:
        filename (str): Destination file path.
        content  (str): Full formatted invoice text.
    """
    ensure_invoice_directory()
    try:
        with open(filename, "w") as file:
            file.write(content)
        print(f"\n  [Invoice saved]: {filename}")
    except IOError as e:
        print(f"[ERROR] Could not write invoice: {e}")
