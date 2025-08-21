# -------------------------------
# Product class
# -------------------------------
from dataclasses import dataclass


@dataclass
class Product:
    """
    Single product with basic validation.
    """
    name: str
    price: float
    quantity: int

    def __post_init__(self) -> None:
        # --- name ---
        self.name = (self.name or "").strip()
        if not self.name:
            raise ValueError("Product name cannot be empty.")
        # Normalize display (make it your own style if you prefer different casing)
        self.name = self.name.title()

        # --- price ---
        try:
            self.price = float(self.price)
        except (TypeError, ValueError):
            raise TypeError("Price must be a number (e.g., 19.99).")
        if self.price < 0:
            raise ValueError("Price cannot be negative.")

        # --- quantity ---
        # allow "3" or 3.0 if whole number, but store as int
        if isinstance(self.quantity, float) and not self.quantity.is_integer():
            raise TypeError("Quantity must be a whole number.")
        try:
            self.quantity = int(self.quantity)
        except (TypeError, ValueError):
            raise TypeError("Quantity must be an integer.")
        if self.quantity < 0:
            raise ValueError("Quantity cannot be negative.")

    # methods
    def update_price(self, new_price: float) -> None:
        """Set a new unit price; freebies allowed (>= 0)."""
        try:
            value = float(new_price)
        except (TypeError, ValueError):
            raise TypeError("New price must be a number.")
        if value < 0:
            raise ValueError("New price cannot be negative.")
        self.price = value

    def update_quantity(self, new_quantity: int) -> None:
        """Set a new quantity; must be >= 0."""
        if isinstance(new_quantity, float) and not new_quantity.is_integer():
            raise TypeError("New quantity must be an integer.")
        try:
            value = int(new_quantity)
        except (TypeError, ValueError):
            raise TypeError("New quantity must be an integer.")
        if value < 0:
            raise ValueError("New quantity cannot be negative.")
        self.quantity = value

    def calculate_total_value(self) -> float:
        """Return price × quantity"""
        return round(self.price * self.quantity, 2)

    def __str__(self) -> str:
        total = self.calculate_total_value()
        return f"{self.name} | price: ${self.price:.2f} | qty: {self.quantity} | total: ${total:.2f}"


# -------------------------------
# Inventory class
# -------------------------------
class ProductNotFoundError(Exception):
    """Custom exception when a product is not found."""


class Inventory:
    def __init__(self) -> None:
        # internal storage, keyed by lowercase name
        self._items: dict[str, Product] = {}

    def _key(self, name: str) -> str:
        return (name or "").strip().lower()

    def add_product(self, product: Product) -> None:
        key = self._key(product.name)
        if key in self._items:
            raise ValueError(f"A product named '{product.name}' already exists.")
        self._items[key] = product

    def search_product(self, name: str) -> Product:
        key = self._key(name)
        if key not in self._items:
            raise ProductNotFoundError(f"Product '{name}' not found.")
        return self._items[key]

    def search_partial(self, text: str) -> list[Product]:
        """Return all products whose name contains the given text (case-insensitive)."""
        key = self._key(text)
        if not key:
            return []
        return sorted(
            (p for k, p in self._items.items() if key in k),
            key=lambda p: p.name.lower()
        )

    def list_products(self) -> list[Product]:
        return sorted(self._items.values(), key=lambda p: p.name.lower())

    def calculate_inventory_value(self) -> float:
        return round(sum(p.calculate_total_value() for p in self._items.values()), 2)


# -------------------------------
# Input helpers
# -------------------------------
def _input_nonempty(prompt: str) -> str:
    value = input(prompt).strip()
    if not value:
        raise ValueError("Input cannot be empty.")
    return value

def _input_float(prompt: str, *, allow_zero: bool = True) -> float:
    raw = _input_nonempty(prompt)
    try:
        num = float(raw)
    except ValueError:
        raise TypeError("Please enter a valid number (e.g., 12 or 12.5).")
    if allow_zero:
        if num < 0:
            raise ValueError("Value cannot be negative.")
    else:
        if num <= 0:
            raise ValueError("Value must be greater than 0.")
    return num

def _input_int(prompt: str, *, allow_zero: bool = True) -> int:
    raw = _input_nonempty(prompt)
    try:
        num = int(raw)
    except ValueError:
        raise TypeError("Please enter a whole number (integer).")
    if allow_zero:
        if num < 0:
            raise ValueError("Value cannot be negative.")
    else:
        if num <= 0:
            raise ValueError("Value must be greater than 0.")
    return num

def _print_header(title: str) -> None:
    line = "-" * max(20, len(title) + 4)
    print(f"\n{line}\n  {title}\n{line}")

def _print_table(products: list[Product]) -> None:
    if not products:
        print("No products to show.")
        return
    name_w = max(len("Name"), *(len(p.name) for p in products))
    price_w = max(len("Price($)"), 10)
    qty_w = max(len("Qty"), 5)
    total_w = max(len("Total($)"), 10)

    print(f"{'Name':<{name_w}}  {'Price($)':>{price_w}}  {'Qty':>{qty_w}}  {'Total($)':>{total_w}}")
    print("-" * (name_w + price_w + qty_w + total_w + 6))
    for p in products:
        print(
            f"{p.name:<{name_w}}  "
            f"{p.price:>{price_w}.2f}  "
            f"{p.quantity:>{qty_w}d}  "
            f"{p.calculate_total_value():>{total_w}.2f}"
        )


# -------------------------------
# Menu action handlers
# -------------------------------
def _ui_add_product(inventory: Inventory) -> None:
    _print_header("Add Product")
    name = _input_nonempty("Name: ")
    price = _input_float("Price (>= 0): ", allow_zero=True)
    quantity = _input_int("Quantity (>= 0): ", allow_zero=True)
    product = Product(name=name, price=price, quantity=quantity)
    inventory.add_product(product)
    print("Product added successfully.")
    print(product)

def _ui_search_product(inventory: Inventory) -> None:
    _print_header("Search Product")
    name = _input_nonempty("Enter product name: ")
    product = inventory.search_product(name)
    print("Found:")
    print(product)

def _ui_search_partial(inventory: Inventory) -> None:
    _print_header("Search by Keyword")
    term = _input_nonempty("Enter part of the name: ")
    results = inventory.search_partial(term)
    if results:
        _print_table(results)
    else:
        print("No matches.")

def _ui_list_products(inventory: Inventory) -> None:
    _print_header("All Products")
    _print_table(inventory.list_products())

def _ui_total_value(inventory: Inventory) -> None:
    _print_header("Total Inventory Value")
    total = inventory.calculate_inventory_value()
    print(f"Total value: ${total:.2f}")

def _ui_update_price(inventory: Inventory) -> None:
    _print_header("Update Product Price")
    name = _input_nonempty("Product name: ")
    product = inventory.search_product(name)
    # freebies allowed on update:
    new_price = _input_float("New price (>= 0): ", allow_zero=True)
    product.update_price(new_price)
    print("Price updated.")
    print(product)

def _ui_update_quantity(inventory: Inventory) -> None:
    _print_header("Update Product Quantity")
    name = _input_nonempty("Product name: ")
    product = inventory.search_product(name)
    new_qty = _input_int("New quantity (>= 0): ", allow_zero=True)
    product.update_quantity(new_qty)
    print("Quantity updated.")
    print(product)


# -------------------------------
# Interactive Menu
# -------------------------------
def main_menu(inventory: Inventory) -> None:
    actions = {
        "1": ("Add product", _ui_add_product),
        "2": ("Search product", _ui_search_product),
        "3": ("List all products", _ui_list_products),
        "4": ("Calculate total inventory value", _ui_total_value),
        "5": ("Update product price", _ui_update_price),
        "6": ("Update product quantity", _ui_update_quantity),
        "7": ("Search by keyword", _ui_search_partial),
        "0": ("Exit", None),
    }

    while True:
        _print_header("Inventory System")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        choice = input("\nChoose an option: ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        action = actions.get(choice)
        if not action:
            print("Invalid option. Please try again.")
            continue

        _, handler = action
        try:
            handler(inventory)  # type: ignore[arg-type]
        except ProductNotFoundError as e:
            print(f"Error: {e}")
        except (TypeError, ValueError) as e:
            print(f"Input error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")


# -------------------------------
# Entry point
# -------------------------------
if __name__ == "__main__":
    inv = Inventory()
    main_menu(inv)
