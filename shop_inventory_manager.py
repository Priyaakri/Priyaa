import json
import os

INVENTORY_FILE = "inventory.json"
LOW_STOCK_LIMIT = 5

def load_inventory():
    """Loads product inventory from the JSON file."""
    if not os.path.exists(INVENTORY_FILE):
        return {}
    with open(INVENTORY_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return {}

def save_inventory(inventory):
    """Saves product inventory permanently to the JSON file."""
    with open(INVENTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(inventory, file, indent=4)

def get_valid_number(prompt, number_type=float, allow_zero=False):
    """Helper function to safely read positive numbers from user input."""
    while True:
        try:
            val = number_type(input(prompt))
            if val < 0 or (not allow_zero and val == 0):
                print("Value must be greater than zero.")
                continue
            return val
        except ValueError:
            print("Invalid input. Please enter a valid number.")

def add_product(inventory):
    """Adds a new product with price and initial quantity."""
    prod_id = input("Enter Product ID: ").strip().upper()
    if prod_id in inventory:
        print("Product ID already exists! Use the update option instead.")
        return

    name = input("Enter Product Name: ").strip().title()
    price = get_valid_number("Enter Product Price (₹): ", float, allow_zero=False)
    quantity = get_valid_number("Enter Initial Quantity: ", int, allow_zero=True)

    inventory[prod_id] = {
        "name": name,
        "price": price,
        "quantity": quantity
    }
    save_inventory(inventory)
    print(f"\nProduct '{name}' (ID: {prod_id}) added successfully!")

def update_product(inventory):
    """Updates an existing product's name, price, or quantity."""
    prod_id = input("Enter Product ID to update: ").strip().upper()
    if prod_id not in inventory:
        print("Product not found.")
        return

    product = inventory[prod_id]
    print(f"Current Details -> Name: {product['name']} | Price: ₹{product['price']:.2f} | Qty: {product['quantity']}")

    new_name = input("Enter new name (or press Enter to keep current): ").strip().title()
    if new_name:
        product["name"] = new_name

    update_price = input("Do you want to update price? (y/n): ").strip().lower()
    if update_price == "y":
        product["price"] = get_valid_number("Enter new price (₹): ", float, allow_zero=False)

    update_qty = input("Do you want to update quantity directly? (y/n): ").strip().lower()
    if update_qty == "y":
        product["quantity"] = get_valid_number("Enter new quantity: ", int, allow_zero=True)

    save_inventory(inventory)
    print("\nProduct updated successfully!")

def delete_product(inventory):
    """Deletes a product from the inventory."""
    prod_id = input("Enter Product ID to delete: ").strip().upper()
    if prod_id in inventory:
        removed = inventory.pop(prod_id)
        save_inventory(inventory)
        print(f"\nDeleted '{removed['name']}' (ID: {prod_id}) from inventory.")
    else:
        print("Product not found.")

def record_stock_movement(inventory, movement_type):
    """Records stock-in (purchase/restock) or stock-out (sale/dispatch)."""
    prod_id = input("Enter Product ID: ").strip().upper()
    if prod_id not in inventory:
        print("Product not found.")
        return

    product = inventory[prod_id]
    qty = get_valid_number(f"Enter quantity for {movement_type}: ", int, allow_zero=False)

    if movement_type == "Stock-In":
        product["quantity"] += qty
        print(f"\nAdded {qty} units to '{product['name']}'. New Stock: {product['quantity']}")
    elif movement_type == "Stock-Out":
        if qty > product["quantity"]:
            print(f"Insufficient stock! Available quantity: {product['quantity']}")
            return
        product["quantity"] -= qty
        print(f"\nRemoved {qty} units from '{product['name']}'. Remaining Stock: {product['quantity']}")
        if product["quantity"] <= LOW_STOCK_LIMIT:
            print(f"WARNING: Low stock alert for '{product['name']}' (Only {product['quantity']} left)!")

    save_inventory(inventory)

def show_low_stock_warnings(inventory):
    """Displays all products whose stock is at or below the low-stock limit."""
    print(f"\n--- Low-Stock Warnings (<= {LOW_STOCK_LIMIT} units) ---")
    low_items = {pid: data for pid, data in inventory.items() if data["quantity"] <= LOW_STOCK_LIMIT}

    if not low_items:
        print("All products have sufficient stock.")
        return

    for pid, data in low_items.items():
        print(f"[LOW STOCK] ID: {pid:<8} | {data['name']:<18} | Qty Left: {data['quantity']}")

def view_inventory(inventory):
    """Displays all products in a clean formatted table."""
    print("\n==================== CURRENT INVENTORY ====================")
    if not inventory:
        print("Inventory is empty.")
        return

    print(f"{'ID':<8} | {'Product Name':<18} | {'Price':<12} | {'Qty':<6} | {'Status'}")
    print("-" * 65)
    for pid, data in inventory.items():
        status = "LOW STOCK!" if data["quantity"] <= LOW_STOCK_LIMIT else "OK"
        print(f"{pid:<8} | {data['name']:<18} | ₹{data['price']:<11.2f} | {data['quantity']:<6} | {status}")

def main():
    inventory = load_inventory()
    while True:
        print("\n====== SHOP INVENTORY MANAGER ======")
        print("1. Add Product")
        print("2. Update Product")
        print("3. Delete Product")
        print("4. Record Stock-In (Add Stock)")
        print("5. Record Stock-Out (Reduce Stock)")
        print("6. Show Low-Stock Warnings")
        print("7. View Full Inventory")
        print("8. Exit")

        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            add_product(inventory)
        elif choice == "2":
            update_product(inventory)
        elif choice == "3":
            delete_product(inventory)
        elif choice == "4":
            record_stock_movement(inventory, "Stock-In")
        elif choice == "5":
            record_stock_movement(inventory, "Stock-Out")
        elif choice == "6":
            show_low_stock_warnings(inventory)
        elif choice == "7":
            view_inventory(inventory)
        elif choice == "8":
            print("Exiting Shop Inventory Manager. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 8.")

if __name__ == "__main__":
    main()
