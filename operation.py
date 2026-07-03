
import datetime

from read_operation  import display_header, display_medicines
from write_operation import save_medicines, generate_invoice_filename, write_invoice

def get_integer_input(prompt, min_val=1):
    """
    Repeatedly prompts until a valid integer >= min_val is entered.

    Args:
        prompt  (str): Text shown to the user.
        min_val (int): Minimum acceptable value (default 1).

    Returns:
        int: The validated integer.
    """
    while True:
        try:
            value = int(input(prompt).strip())
            if value < min_val:
                print(f"  [ERROR] Please enter a value of at least {min_val}.")
            else:
                return value
        except ValueError:
            print("  [ERROR] Invalid input. Please enter a whole number.")


def get_non_empty_string(prompt):
    """
    Repeatedly prompts until a non-empty string is provided.

    Args:
        prompt (str): Text shown to the user.

    Returns:
        str: The validated, stripped string.
    """
    while True:
        value = input(prompt).strip()
        if value == "":
            print("  [ERROR] This field cannot be empty.")
        else:
            return value


def get_medicine_choice(prompt, medicines):
    """
    Prompts the user to select a medicine by list number.

    Args:
        prompt    (str):        Text shown to the user.
        medicines (list[dict]): Current inventory list.

    Returns:
        int: Zero-based index of the chosen medicine.
    """
    while True:
        choice = get_integer_input(prompt, min_val=1)
        if choice <= len(medicines):
            return choice - 1   # Convert to 0-based index
        print(f"  [ERROR] Please enter a number between 1 and {len(medicines)}.")


def get_unit_type():
  
    while True:
        unit = input("  Unit type - Enter 'T' for Tablet or 'S' for Strip: ").strip().upper()
        if unit == "T":
            return "tablet"
        elif unit == "S":
            return "strip"
        else:
            print("  [ERROR] Invalid choice. Enter 'T' or 'S'.")

def process_sale(medicines, inventory_file):
    """
    Handles a complete sales transaction.

    Business rules:
      - Multiple medicines can be added to one cart.
      - 5 % discount when buying 2+ strips of the same medicine.
      - Stock is deducted and persisted after confirmation.
      - A timestamped SALE invoice is written to the invoices/ folder.

    Args:
        medicines      (list[dict]): In-memory inventory (mutated in place).
        inventory_file (str):        Path to the inventory text file.
    """
    display_header("SELL MEDICINE - SALES INVOICE")
    display_medicines(medicines)

    if len(medicines) == 0:
        print("  No medicines available.")
        return

    customer_name    = get_non_empty_string("  Enter Customer Name: ")
    transaction_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cart        = []    # Each element: one line item in the sale
    grand_total = 0.0

    while True:
        print("\n  --- Add Medicine to Cart ---")
        med_index = get_medicine_choice("  Select medicine number: ", medicines)
        med       = medicines[med_index]

        if med["quantity"] == 0:
            print(f"  [ERROR] '{med['name']}' is OUT OF STOCK. Choose another.")
            continue

        unit_type = get_unit_type()
        quantity  = get_integer_input("  Enter quantity: ", min_val=1)

        tablets_needed = (
            quantity * med["tablets_per_strip"] if unit_type == "strip" else quantity
        )

        # Stock check
        if tablets_needed > med["quantity"]:
            available_strips = med["quantity"] // med["tablets_per_strip"]
            print(
                f"  [ERROR] Insufficient stock.\n"
                f"          Available: {med['quantity']} tablets "
                f"/ {available_strips} strips."
            )
            continue

        # Discount: 5 % when buying 2+ strips
        discount_rate = 0.05 if (unit_type == "strip" and quantity >= 2) else 0.0

        rate         = med["rate_per_strip"] if unit_type == "strip" else med["rate_per_tablet"]
        base_cost    = quantity * rate
        discount_amt = base_cost * discount_rate
        item_total   = base_cost - discount_amt
        grand_total += item_total

        cart.append({
            "name":          med["name"],
            "brand":         med["brand"],
            "unit_type":     unit_type,
            "quantity":      quantity,
            "tablets_used":  tablets_needed,
            "rate":          rate,
            "base_cost":     base_cost,
            "discount_rate": discount_rate,
            "discount_amount": discount_amt,
            "item_total":    item_total,
            "med_index":     med_index,
        })

        print(
            f"\n  Added: {med['name']} | Qty: {quantity} {unit_type}(s) "
            f"| Discount: Rs.{discount_amt:.2f} | Subtotal: Rs.{item_total:.2f}"
        )

        more = input("\n  Add another medicine? (Y/N): ").strip().upper()
        if more != "Y":
            break

    if len(cart) == 0:
        print("  No items in cart. Transaction cancelled.")
        return

    # Deduct stock and persist
    for item in cart:
        medicines[item["med_index"]]["quantity"] -= item["tablets_used"]
    save_medicines(inventory_file, medicines)

    # Build invoice text
    lines = [
        "=" * 60,
        "         MEDSTORE PVT. LTD.",
        "         SALES / VAT INVOICE",
        "=" * 60,
        f"  Customer Name  : {customer_name}",
        f"  Date & Time    : {transaction_date}",
        "-" * 60,
        f"  {'Medicine':<22} {'Unit':<8} {'Qty':<6} "
        f"{'Rate':>8}  {'Discount':>10}  {'Total':>10}",
        "-" * 60,
    ]

    for item in cart:
        lines.append(
            f"  {item['name']:<22} {item['unit_type']:<8} {item['quantity']:<6} "
            f"Rs.{item['rate']:>6.2f}  Rs.{item['discount_amount']:>7.2f}  "
            f"Rs.{item['item_total']:>7.2f}"
        )
        lines.append(f"    Brand: {item['brand']}")
        if item["discount_rate"] > 0:
            lines.append(
                f"    * Discount applied: {int(item['discount_rate'] * 100)}% "
                f"(2+ strips purchased)"
            )

    lines += [
        "-" * 60,
        f"  {'GRAND TOTAL':>50} Rs.{grand_total:>7.2f}",
        "=" * 60,
        "  Thank you for your purchase!",
        "=" * 60,
    ]

    invoice_content = "\n".join(lines)
    print("\n" + invoice_content)

    invoice_file = generate_invoice_filename("SALE")
    write_invoice(invoice_file, invoice_content)


def process_restock(medicines, inventory_file):
    """
    Handles a complete restock transaction.

    - Multiple medicines can be restocked from one supplier in one session.
    - Stock is incremented and persisted after confirmation.
    - A timestamped RESTOCK purchase note is written to the invoices/ folder.

    Args:
        medicines      (list[dict]): In-memory inventory (mutated in place).
        inventory_file (str):        Path to the inventory text file.
    """
    display_header("RESTOCK MEDICINE - PURCHASE NOTE")
    display_medicines(medicines)

    if len(medicines) == 0:
        print("  No medicines in inventory to restock.")
        return

    supplier_name    = get_non_empty_string("  Enter Supplier / Vendor Name: ")
    transaction_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    restock_items = []
    grand_total   = 0.0

    while True:
        print("\n  --- Select Medicine to Restock ---")
        med_index = get_medicine_choice("  Select medicine number: ", medicines)
        med       = medicines[med_index]

        unit_type = get_unit_type()
        quantity  = get_integer_input("  Enter quantity to restock: ", min_val=1)

        if unit_type == "strip":
            tablets_added = quantity * med["tablets_per_strip"]
            rate          = med["rate_per_strip"]
        else:
            tablets_added = quantity
            rate          = med["rate_per_tablet"]

        item_total   = quantity * rate
        grand_total += item_total

        restock_items.append({
            "name":         med["name"],
            "brand":        med["brand"],
            "unit_type":    unit_type,
            "quantity":     quantity,
            "tablets_added": tablets_added,
            "rate":         rate,
            "item_total":   item_total,
            "med_index":    med_index,
        })

        print(
            f"\n  Restocked: {med['name']} | Qty: {quantity} {unit_type}(s) "
            f"| Subtotal: Rs.{item_total:.2f}"
        )

        more = input("\n  Restock another medicine? (Y/N): ").strip().upper()
        if more != "Y":
            break

    if len(restock_items) == 0:
        print("  No items added. Restock cancelled.")
        return

    # Add tablets to stock and persist
    for item in restock_items:
        medicines[item["med_index"]]["quantity"] += item["tablets_added"]
    save_medicines(inventory_file, medicines)

    # Build restock note text
    lines = [
        "=" * 60,
        "         MEDSTORE PVT. LTD.",
        "         PURCHASE / RESTOCK NOTE",
        "=" * 60,
        f"  Supplier Name  : {supplier_name}",
        f"  Date & Time    : {transaction_date}",
        "-" * 60,
        f"  {'Medicine':<22} {'Unit':<8} {'Qty':<6} "
        f"{'Rate':>8}  {'Total':>10}",
        "-" * 60,
    ]

    for item in restock_items:
        lines.append(
            f"  {item['name']:<22} {item['unit_type']:<8} {item['quantity']:<6} "
            f"Rs.{item['rate']:>6.2f}  Rs.{item['item_total']:>7.2f}"
        )
        lines.append(f"    Brand: {item['brand']}")

    lines += [
        "-" * 60,
        f"  {'GRAND TOTAL':>46} Rs.{grand_total:>7.2f}",
        "=" * 60,
        "  Stock has been updated successfully.",
        "=" * 60,
    ]

    note_content = "\n".join(lines)
    print("\n" + note_content)

    note_file = generate_invoice_filename("RESTOCK")
    write_invoice(note_file, note_content)
