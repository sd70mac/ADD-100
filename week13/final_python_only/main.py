# Main Program goes here.

import os
import sys
import pie_in_the_sky
import menu


# I know I need to call the functions in main() so that they actually run!
def main():
    """
    Main function to run the Pie in the Sky order process.
    No parameters are passed to this function, and it does not return any values."""
    pie_in_the_sky.clear_screen()
    customer_info = pie_in_the_sky.get_customer_info()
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
    pie_in_the_sky.show_popular_orders(popular_orders=popular_orders)

    past_orders = pie_in_the_sky.get_past_orders(customer_info=customer_info)[-5:]
    pie_in_the_sky.show_past_orders(past_orders=past_orders)
    order = pie_in_the_sky.select_past_order(past_orders=past_orders)
    if order is None:
        order = pie_in_the_sky.get_order(menus=available_menus)
        if order is None:
            print("Order cancelled.")
            return
    if not order:
        print("No items selected. Order cancelled.")
        return

    subtotal, tax, total, unpriced = pie_in_the_sky.calculate_order_total(order)
    print(f"Subtotal: ${subtotal:.2f}")
    print(
        f"Woodstock sales tax ({pie_in_the_sky.SALES_TAX_RATE * 100:.2f}%): "
        f"${tax:.2f}"
    )
    if unpriced:
        print(f"Could not price these items: {', '.join(unpriced)}")
    print(f"Total: ${total:.2f}")

    pie_in_the_sky.print_bill(order=order, total=total)
    pie_in_the_sky.open_order_file(
        order=order, total=total, customer_info=customer_info
    )


## Run the main function when the file is executed
if __name__ == "__main__":
    main()
