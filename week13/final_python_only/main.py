# Main Program goes here.

import os
import pie_in_the_sky
import menu


# I know I need to call the functions in main() so that they actually run!
def run_customer_order():
    """
    Process one customer order.
    :return: True when the user requested to quit; otherwise False.
    """
    pie_in_the_sky.clear_screen()
    customer_info = pie_in_the_sky.get_customer_info()
    if customer_info is None:
        return True
    print(f"Welcome To Pie In The Sky, {customer_info['name']}!")

    menu_dir = os.path.dirname(os.path.abspath(__file__))
    food_menu = menu.Menu(os.path.join(menu_dir, "menu.txt"))
    dessert_menu = menu.Menu(os.path.join(menu_dir, "dessert_menu.txt"))
    available_menus = (
        ("food", food_menu.get_menu()),
        ("dessert", dessert_menu.get_menu()),
    )
    pie_in_the_sky.show_menus_with_codes(menus=available_menus)

    popular_orders = pie_in_the_sky.get_popular_orders()
    pie_in_the_sky.show_popular_orders(
        popular_orders=popular_orders, menus=available_menus
    )

    past_orders = pie_in_the_sky.get_past_orders(customer_info=customer_info)[-5:]
    pie_in_the_sky.show_past_orders(past_orders=past_orders)
    order, action = pie_in_the_sky.select_saved_order(
        past_orders=past_orders, popular_orders=popular_orders
    )
    if action == "quit":
        print("Goodbye.")
        return True
    if action == "cancel":
        print("Order cancelled.")
        return False
    if action == "new":
        order, action = pie_in_the_sky.get_order(menus=available_menus)
    elif action == "selected":
        order, action = pie_in_the_sky.amend_saved_order(
            order=order, menus=available_menus
        )
    if action == "quit":
        print("Goodbye.")
        return True
    if action == "cancel":
        print("Order cancelled.")
        return False
    if not order:
        print("No items selected. Order cancelled.")
        return False

    subtotal, tax, total, unpriced = pie_in_the_sky.calculate_order_total(order)
    print(f"Subtotal: ${subtotal:.2f}")
    print(
        f"Woodstock sales tax ({pie_in_the_sky.SALES_TAX_RATE * 100:.2f}%): "
        f"${tax:.2f}"
    )
    if unpriced:
        print(f"Could not price these items: {', '.join(unpriced)}")
    print(f"Total: ${total:.2f}")

    confirmation = pie_in_the_sky.confirm_order()
    if confirmation == "quit":
        print("Goodbye.")
        return True
    if confirmation == "cancel":
        print("Order cancelled.")
        return False

    pie_in_the_sky.print_bill(
        order=order, total=total, customer_info=customer_info
    )
    pie_in_the_sky.open_order_file(
        order=order, total=total, customer_info=customer_info
    )
    return False


def main():
    """
    Run successive customer orders until the user quits or interrupts.
    :return: None
    """
    while True:
        try:
            if run_customer_order():
                return
        except KeyboardInterrupt:
            print("\nInterrupted. Exiting.")
            return


## Run the main function when the file is executed
if __name__ == "__main__":
    main()
