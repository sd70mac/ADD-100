"""
ASSIGNMENT 10B: SPRINT 4 - Data Persistence: Writing to Files
Project: Pie in the Sky
Developer: John George
"""

# GLOBAL CONSTANTS (Pantry Rules)
MENU_FILE = "menu.txt"  # Path to the menu file, I may rename this later.
ORDER_FILE = "orders.csv"  # Path to the orders file, I may rename this later.  I'm using this to handle popular orders right now.
RECEIPT_LOG_FILE = (
    "receipts.log"  # Path to the receipts log file, also I may rename this later.
)

# Docstrings can get pulled into documentation, unlike regular comments.  Sphinx can be used to generate documentation from docstrings.  
"""
The menu file to contain the following sections: "Appetizers", "Entrees", "Drinks", "Desserts"
The menu file should be structured in a way that each section is clearly defined, as well as easy to read, and each item within the sections is listed with its corresponding price.
"""
CATEGORIES = (
    "Appetizers",
    "Entrees",
    "Drinks",
    "Desserts",
)  # These categories were useful during development, but I am not currently using them because I'm reading in from configuration files.  I will keep them for now, just in case.  
#import statements
import os
import sys
import datetime
import ast
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import menu

SALES_TAX_RATE = Decimal("0.0875")
CATEGORY_CODE_BASES = {
    "appetizers": 100,
    "pies": 200,
    "other entrees": 300,
    "soups": 400,
    "sandwiches": 500,
    "pastas": 600,
    "drinks": 700,
    "dessert pies": 800,
    "other desserts": 900,
}
"""
These code base numbers are used to generate three-digit codes for menu items. Each category has a base code, and items within that category are assigned codes sequentially starting from that base.
"""

def _category_code_details(menu_label, category):
    """
    Return the display label and code base for a menu category.
    
    :param menu_label: The label of the menu (e.g., "food" or "dessert").
    :param category: The category of items (e.g., "Appetizers", "Entrees").
    :return: A tuple containing the display label and code base for the category.
    """
    code_category = category.casefold()
    display_category = category
    if menu_label.casefold() == "dessert" and code_category == "pies":
        code_category = "dessert pies"
        display_category = "Dessert Pies"
    try:
        return display_category, CATEGORY_CODE_BASES[code_category]
    except KeyError as error:
        raise ValueError(
            f"No item-code range is configured for {display_category}."
        ) from error


def _get_item_codes(available_items, code_base, category):
    """
    Return a dictionary mapping three-digit codes to available items for a category.
    
    :param available_items: A list of available items for the given category.
    :param code_base: The first three-digit code reserved for this category.
    :param category: The category of items.
    :return: A dictionary mapping three-digit codes to available items.
    """
    if len(available_items) > 100:
        raise ValueError(f"{category} has more items than its code range supports.")
    return {
        str(code_base + index): item for index, item in enumerate(available_items)
    }


def clear_screen():
    """
    Helper function to clear the console screen.

    This function uses the appropriate command based on the operating system to clear the console screen.
    
    :return: None
    """
    _ = os.system("cls" if os.name == "nt" else "clear")


def get_available_items(category):
    """
    Read the menu file and return a list of available items for the given category.
    :param category: The category of items to retrieve.
    
    :return: A list of available items for the given category.
    """
    # Refactoring as a shell function that will call the Menu class.
    try:
        with open(MENU_FILE, "r") as menu_file:
            for line in menu_file:
                if ":" not in line:
                    continue

                menu_category, details = line.strip().split(":", 1)
                if menu_category.strip().lower() == category.lower():
                    return [item.strip() for item in details.split(",")]

    except FileNotFoundError:
        print(f"Error: The file {MENU_FILE} was not found.")

    return []


def get_items_for_category(
    category, available_items, code_base, selected_items=None
):
    """
    Allow the user to select items from the available items for a category.

    :param category: The category of items to select from.
    :param available_items: A list of available items for the given category.
    :param code_base: The first three-digit code reserved for this category.
    :param selected_items: A list of items that have already been selected for this category (optional).
    :return: The selected items and an action (continue, back, cancel, or quit).
    """
    if not available_items:
        print(f"No items are available in {category}.")
        return [], "continue"

    print(f"\nSelect items from {category}:")
    item_codes = _get_item_codes(available_items, code_base, category)
    for code, item in item_codes.items():
        print(f"{code}: {item}")

    selected_items = list(selected_items or [])
    if selected_items:
        print(f"Current selections: {', '.join(selected_items)}")
    while True:
        selection = input(
            f"Enter a three-digit code or item name (comma-separated); press Enter "
            f"when finished with {category}, type 'back' to go back, "
            f"'cancel' to cancel this order, or 'quit'/'exit' to quit: "
        ).strip()
        if selection.casefold() == "back":
            return selected_items, "back"
        if selection.casefold() == "cancel":
            return None, "cancel"
        if selection.casefold() in {"quit", "exit"}:
            return None, "quit"
        if not selection:
            return selected_items, "continue"

        matched_items = []
        for token in selection.split(","):
            token = token.strip()
            if token in item_codes:
                matched_items.append(item_codes[token])
                continue

            token_key = token.casefold()
            match = next(
                (
                    item
                    for item in available_items
                    if token_key
                    in (item.casefold(), item.split(" ($", 1)[0].strip().casefold())
                ),
                None,
            )
            if match is None:
                print("That code or item is not available in this category.")
                break
            matched_items.append(match)
        else:
            selected_items.extend(matched_items)


def show_menus_with_codes(menus):
    """
    Display every loaded menu item with its selectable three-digit code.

    :param menus: A list of menu labels paired with dictionaries of categories and items.
    :return: None
    """
    for menu_label, menu_items in menus:
        print(f"\n{menu_label.title()} Menu:")
        for category, available_items in menu_items.items():
            display_category, code_base = _category_code_details(
                menu_label, category
            )
            print(f"\n{display_category}:")
            item_codes = _get_item_codes(
                available_items, code_base, display_category
            )
            for code, item in item_codes.items():
                print(f"\t{code}: {item}")


def get_customer_info():
    """
    A function to get customer information.

    No arguments are passed to this function, and it returns a dictionary with customer information details.
    :return: A dictionary containing customer information.
    """
    try:
        name = input("Customer Name (type 'quit' or 'exit' to exit): ").strip()
        if not name: 
            print("No name entered. Continuing as Guest.")
            return {"name": "Guest"}
        if name.casefold() in {"quit", "exit"}:
            return None
        name = name.title()
    except ValueError:
        print("Invalid input. Continuing as Guest.")
        return {"name": "Guest"}
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(e)
    return {"name": name}


def get_past_orders(customer_info):
    """
    Retrieve the available past orders.

    :param customer_info: Customer information containing their name.
    :return: A list of past orders recorded for that customer.
    """
    customer_key = _normalize_customer_name(customer_info.get("name"))
    try:
        with open(RECEIPT_LOG_FILE, "r", encoding="utf-8") as receipts:
            past_orders = []
            for line_number, line in enumerate(receipts, start=1):
                logged_customer = _parse_logged_customer(
                    line, RECEIPT_LOG_FILE, line_number
                )
                if logged_customer is None:
                    continue
                items = _parse_logged_order(line, RECEIPT_LOG_FILE, line_number)
                if (
                    items is not None
                    and _normalize_customer_name(logged_customer) == customer_key
                ):
                    past_orders.append(items)
            return past_orders
    except FileNotFoundError:
        return []


def _normalize_customer_name(name):
    """
    Normalize the customer name for comparison.

    :param name: The customer name to normalize.
    :return: The normalized customer name.
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Customer name must be a non-empty string.")
    return " ".join(name.split()).casefold()


def _parse_logged_customer(line, file_path, line_number):
    """
    Parse the customer name from a logged order line.

    :param line: The line from the log file to parse.
    :param file_path: The path to the log file.
    :param line_number: The line number in the log file.
    :return: The parsed customer name or None if parsing fails.
    """
    _, separator, customer_text = line.rstrip("\r\n").rpartition(
        "\tCustomer: "
    )
    if not separator:
        return None
    try:
        customer_name = json.loads(customer_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid customer data on line {line_number} of {file_path}."
        ) from error
    if not isinstance(customer_name, str) or not customer_name.strip():
        raise ValueError(
            f"Invalid customer name on line {line_number} of {file_path}."
        )
    return customer_name


def _parse_logged_order(line, file_path, line_number):
    """
    Parse the order items from a logged order line.

    :param line: The line from the log file to parse.
    :param file_path: The path to the log file.
    :param line_number: The line number in the log file.
    :return: The parsed order items or None if parsing fails.
    """
    line = line.strip()
    if not line:
        return None
    if not line.startswith("Order: "):
        raise ValueError(f"Invalid order record on line {line_number} of {file_path}.")

    order_text, separator, _ = line[len("Order: ") :].rpartition(", Total: $")
    if not separator:
        raise ValueError(f"Invalid order record on line {line_number} of {file_path}.")
    try:
        items = ast.literal_eval(order_text)
    except (SyntaxError, ValueError) as error:
        raise ValueError(
            f"Invalid order data on line {line_number} of {file_path}."
        ) from error
    if not isinstance(items, list) or not all(
        isinstance(item, str) for item in items
    ):
        raise ValueError(f"Invalid order items on line {line_number} of {file_path}.")
    return items


def show_past_orders(past_orders):
    """
    Display the available past orders.

    :param past_orders: A list of past orders to display.
    :return: None
    """
    print("Here are your past orders:")
    if not past_orders:
        print("No past orders found.")
        return
    for index, order in enumerate(past_orders, start=1):
        print(f"{index}. {', '.join(order)}")


def select_saved_order(past_orders, popular_orders):
    """
    Select a past or popular order, or start a new one.

    :param past_orders: A list of past orders to choose from.
    :param popular_orders: A list of popular orders to choose from.
    :return: A tuple containing the selected order and the action taken.
    """
    if not past_orders and not popular_orders:
        return None, "new"

    while True:
        selection = input(
            "Choose a past-order number or popular-order letter (A-E), "
            "press Enter for a new order, 'cancel' to cancel, or "
            "'quit'/'exit' to exit: "
        ).strip()
        if selection.casefold() == "cancel":
            return None, "cancel"
        if selection.casefold() in {"quit", "exit"}:
            return None, "quit"
        if not selection:
            return None, "new"
        popular_code = selection.upper()
        if popular_code in "ABCDE":
            popular_index = ord(popular_code) - ord("A")
            if popular_index < len(popular_orders):
                return list(popular_orders[popular_index][0]), "selected"
        try:
            order_number = int(selection)
        except ValueError:
            order_number = 0
        if 1 <= order_number <= len(past_orders):
            return list(past_orders[order_number - 1]), "selected"
        print(
            "That order selection is not available. "
            "Choose a listed number or letter."
        )


def get_popular_orders():
    """
    Return up to five order combinations, ranked by frequency.

    :param: None
    :return: A list of tuples containing the order and its frequency.
    """
    counts = {}
    examples = {}
    try:
        with open(ORDER_FILE, "r", encoding="utf-8") as orders:
            for line_number, line in enumerate(orders, start=1):
                items = _parse_logged_order(line, ORDER_FILE, line_number)
                if not items:
                    continue
                key = tuple(sorted(item.strip().casefold() for item in items))
                counts[key] = counts.get(key, 0) + 1
                examples.setdefault(key, items)
    except FileNotFoundError:
        return []

    ranked_orders = sorted(counts, key=lambda key: (-counts[key], key))[:5]
    return [(examples[key], counts[key]) for key in ranked_orders]


def _get_item_code_lookup(menus):
    """
    Return a dictionary mapping item names to their three-digit codes.

    :param menus: A list of menu labels paired with dictionaries of categories and items.
    :return: A dictionary mapping item names to their three-digit codes."""
    item_codes = {}
    ambiguous_items = set()
    for menu_label, menu_items in menus:
        for category, available_items in menu_items.items():
            display_category, code_base = _category_code_details(
                menu_label, category
            )
            for code, item in _get_item_codes(
                available_items, code_base, display_category
            ).items():
                item_keys = (
                    item.strip().casefold(),
                    item.split(" ($", 1)[0].strip().casefold(),
                )
                for item_key in dict.fromkeys(item_keys):
                    if item_key in item_codes and item_codes[item_key] != code:
                        ambiguous_items.add(item_key)
                    else:
                        item_codes[item_key] = code
    return {
        item: code
        for item, code in item_codes.items()
        if item not in ambiguous_items
    }


def show_popular_orders(popular_orders, menus):
    """
    Display the most frequently ordered combinations.

    :param popular_orders: A list of tuples containing the order and its frequency.
    :param menus: A list of menu labels paired with dictionaries of categories and items.
    :return: None"""
    print("Here are the five most popular orders (type A-E to select one):")
    if not popular_orders:
        print("No popular orders found.")
        return
    item_codes = _get_item_code_lookup(menus)
    for popular_code, (order, count) in zip("ABCDE", popular_orders):
        coded_items = []
        for item in order:
            item_code = item_codes.get(item.strip().casefold())
            if item_code is None:
                item_code = item_codes.get(
                    item.split(" ($", 1)[0].strip().casefold()
                )
            if item_code is None:
                coded_items.append(f"No menu code: {item}")
            else:
                coded_items.append(f"{item_code}: {item}")
        print(f"{popular_code}: {', '.join(coded_items)} ({count} orders)")


def amend_saved_order(order, menus):
    """
    Offer to add menu items to a selected past or popular order.
    
    :param order: The selected past or popular order.
    :param menus: A list of menu labels paired with dictionaries of categories and items.
    :return: A tuple containing the amended order and the action taken."""
    while True:
        selection = input(
            "Type 'add' to add items, press Enter to continue to totals, "
            "'cancel' to cancel, or 'quit'/'exit' to exit: "
        ).strip().casefold()
        if selection in {"", "continue"}:
            return list(order), "complete"
        if selection == "cancel":
            return None, "cancel"
        if selection in {"quit", "exit"}:
            return None, "quit"
        if selection == "add":
            additional_items, action = get_order(menus)
            if action != "complete":
                return None, action
            return list(order) + additional_items, "complete"
        print("Enter 'add', press Enter to continue, or choose cancel/quit.")


def confirm_order():
    """
    Ask the customer whether to place, cancel, or quit after seeing totals.

    :return: The action taken (continue, cancel, or quit)."""
    while True:
        selection = input(
            "Type 'continue' to place this order, 'cancel' to discard it, "
            "or 'quit'/'exit' to quit: "
        ).strip().casefold()
        if selection == "continue":
            return "continue"
        if selection == "cancel":
            return "cancel"
        if selection in {"quit", "exit"}:
            return "quit"
        print("Please enter 'continue', 'cancel', or 'quit'.")


def get_order(menus):
    """
    Collect an order by prompting for items in each loaded menu category.

    :param menus: Menu labels paired with dictionaries of categories and items.
    :return: The order and an action (complete, cancel, or quit)."""
    item_codes = {}
    categories = []
    for menu_label, menu_items in menus:
        for category, available_items in menu_items.items():
            display_category, code_base = _category_code_details(
                menu_label, category
            )
            categories.append(
                (display_category, available_items, code_base)
            )
            category_codes = _get_item_codes(
                available_items, code_base, display_category
            )
            for code, item in category_codes.items():
                if code in item_codes:
                    raise ValueError(f"Duplicate menu item code: {code}")
                item_codes[code] = item

    selected_by_category = [[] for _ in categories]
    while True:
        print(
            "Enter three-digit item codes separated by commas for a quick order; "
            "press Enter to browse categories, 'cancel' to cancel this order, "
            "or 'quit'/'exit' to quit."
        )
        while True:
            selection = input("Item codes: ").strip()
            if selection.casefold() == "cancel":
                return None, "cancel"
            if selection.casefold() in {"quit", "exit"}:
                return None, "quit"
            if not selection:
                break
            codes = [code.strip() for code in selection.split(",")]
            if all(code in item_codes for code in codes):
                return [item_codes[code] for code in codes], "complete"
            print("One or more codes are invalid. Enter valid three-digit codes.")

        category_index = 0
        while category_index < len(categories):
            display_category, available_items, code_base = categories[
                category_index
            ]
            selected_items, quit_requested = get_items_for_category(
                category=display_category,
                available_items=available_items,
                code_base=code_base,
                selected_items=selected_by_category[category_index],
            )
            if quit_requested == "continue":
                selected_by_category[category_index] = selected_items
                category_index += 1
            elif quit_requested == "back":
                selected_by_category[category_index] = selected_items
                if category_index == 0:
                    print("Returning to quick item-code entry.")
                    break
                category_index -= 1
            else:
                return None, quit_requested
        else:
            order = [
                item
                for category_items in selected_by_category
                for item in category_items
            ]
            return order, "complete"


def calculate_bill(order):
    """
    Return the total for the order.

    :param order: A list of ordered items.
    :return: The total cost of the order."""
    return calculate_order_total(order)[2]


def calculate_order_total(order):
    """
    Return the subtotal, sales tax, total, and unpriced items.

    :param order: A list of ordered items.
    :return: A tuple containing the subtotal, sales tax, total, and a list of any unpriced items.
    """
    menu_dir = os.path.dirname(os.path.abspath(__file__))
    prices = {}

    for menu_file in ("menu.txt", "dessert_menu.txt"):
        menu_items = menu.Menu(os.path.join(menu_dir, menu_file)).get_menu()
        for items in menu_items.values():
            for item in items:
                try:
                    name, price_text = item.rsplit(" ($", 1)
                    if not price_text.endswith(")"):
                        raise ValueError
                    price = Decimal(price_text[:-1])
                except (ValueError, InvalidOperation):
                    name = item
                    price = None
                prices[item.strip().casefold()] = price
                prices[name.strip().casefold()] = price

    subtotal = Decimal("0.00")
    unpriced = []
    for item in order:
        item_key = item.strip().casefold()
        price = prices.get(item_key)
        if price is None:
            unpriced.append(item)
        else:
            subtotal += price

    tax = (subtotal * SALES_TAX_RATE).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    return subtotal, tax, subtotal + tax, unpriced


def print_bill(order, total, customer_info):
    """
    Print the order and its total.

    :param order: A list of ordered items.
    :param total: The total cost of the order.
    :param customer_info: Customer information containing their name.
    :return: None
    """
    customer_name = customer_info.get("name")
    _normalize_customer_name(customer_name)
    timestamp = (
        datetime.datetime.now()
    )  # I had to move timestamp here because it was being called earlier than it was before.
    order_str = f"Order: {order}, Total: ${total:.2f}, Timestamp: {timestamp}\n"
    receipt_record = (
        f"{order_str.rstrip()}\tCustomer: "
        f"{json.dumps(customer_name, ensure_ascii=False)}\n"
    )
    try:
        with open(RECEIPT_LOG_FILE, "a", encoding="utf-8") as orders:
            orders.write(receipt_record)
            pass
    except FileNotFoundError:
        print(f"Error: The file {RECEIPT_LOG_FILE} was not found.")
    except IOError:
        print(f"Error: An I/O error occurred while trying to open {RECEIPT_LOG_FILE}.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    print(order_str)

    pass


def open_order_file(order, total, customer_info):
    """
    Open the order file for writing.
    
    :param order: A list of ordered items.
    :param total: The total cost of the order.
    :param customer_info: Customer information.
    :return: None
    """
    timestamp = (
        datetime.datetime.now()
    )  # I had to move timestamp here because it was being called earlier than it was before.
    order_str = f"Order: {order}, Total: ${total:.2f}, Timestamp: {timestamp}\n"
    try:
        with open(ORDER_FILE, "a") as orders:
            timestamp = datetime.datetime.now()
            orders.write(order_str)
            # I will change this later, this is just a demo.
            pass
    except FileNotFoundError:
        print(f"Error: The file {ORDER_FILE} was not found.")
    except IOError:
        print(f"Error: An I/O error occurred while trying to open {ORDER_FILE}.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
