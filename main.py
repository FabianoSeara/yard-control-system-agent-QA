"""
main.py
-------
Program entry point. This is where the user interacts with the system,
through a menu in the terminal. This file only handles the "conversation"
with the user (showing the menu, reading what they type) — the real work
is done by the functions in operations.py.

To run:
    python3 main.py
"""

import database
import operations


def clear_screen():
    print("\n" * 2)


def pause():
    input("\nPress ENTER to continue...")


def display_menu():
    print("=" * 50)
    print("   CONTAINER YARD CONTROL SYSTEM")
    print("=" * 50)
    print("1. Register new container")
    print("2. List containers")
    print("3. Search container by number")
    print("4. Update container status")
    print("5. Move container (block/row/tier)")
    print("6. Yard statistics")
    print("0. Exit")
    print("=" * 50)


def register_screen():
    print("\n--- REGISTER NEW CONTAINER ---")
    number = input("Container number (e.g. MSKU1234567): ").strip()
    type = input("Type (e.g. 20' Dry, 40' Reefer, 40' HC): ").strip()
    client_vessel = input("Client / Vessel: ").strip()
    block = input("Block (e.g. A, B, C): ").strip()
    row = input("Row (e.g. 01, 02): ").strip()
    tier = input("Tier (e.g. 1, 2, 3): ").strip()
    notes = input("Notes (optional): ").strip()

    if not number or not type or not block:
        print("\n⚠ Number, type and block are required.")
        return

    success, message = operations.register_container(
        number, type, client_vessel, block, row, tier, notes
    )
    symbol = "✔" if success else "⚠"
    print(f"\n{symbol} {message}")


def print_container(c):
    print("-" * 50)
    print(f"Number:        {c['container_number']}")
    print(f"Type:          {c['type']}")
    print(f"Client/Vessel: {c['client_vessel']}")
    print(f"Position:      Block {c['block']} / Row {c['row']} / Tier {c['tier']}")
    print(f"Status:        {c['status']}")
    print(f"Entry:         {c['entry_date']}")
    print(f"Exit:          {c['exit_date'] or '-'}")
    if c["notes"]:
        print(f"Notes:         {c['notes']}")


def list_screen():
    print("\n--- LIST CONTAINERS ---")
    print("Filter by status? (leave blank to list all)")
    print(f"Options: {', '.join(operations.VALID_STATUSES)}")
    status = input("Status: ").strip()
    status = status if status else None

    results = operations.list_containers(status=status)

    if not results:
        print("\nNo containers found.")
        return

    print(f"\n{len(results)} container(s) found:")
    for c in results:
        print_container(c)
    print("-" * 50)


def search_screen():
    print("\n--- SEARCH CONTAINER ---")
    number = input("Container number: ").strip()
    result = operations.search_container(number)

    if result is None:
        print(f"\n⚠ Container {number.upper()} not found.")
        return

    print()
    print_container(result)
    print("-" * 50)


def update_status_screen():
    print("\n--- UPDATE STATUS ---")
    number = input("Container number: ").strip()
    print(f"Available statuses: {', '.join(operations.VALID_STATUSES)}")
    new_status = input("New status: ").strip()

    success, message = operations.update_status(number, new_status)
    symbol = "✔" if success else "⚠"
    print(f"\n{symbol} {message}")


def move_screen():
    print("\n--- MOVE CONTAINER ---")
    number = input("Container number: ").strip()
    block = input("New block: ").strip()
    row = input("New row: ").strip()
    tier = input("New tier: ").strip()

    success, message = operations.update_position(number, block, row, tier)
    symbol = "✔" if success else "⚠"
    print(f"\n{symbol} {message}")


def statistics_screen():
    print("\n--- YARD STATISTICS ---")
    data = operations.statistics()

    print(f"\nTotal registered containers: {data['total']}")

    print("\nBy status:")
    for line in data["by_status"]:
        print(f"  {line['status']:<20} {line['quantity']}")

    print("\nOccupancy by block (containers still in the yard):")
    if not data["by_block"]:
        print("  No active containers in the yard.")
    for line in data["by_block"]:
        print(f"  Block {line['block']:<10} {line['quantity']}")


def main():
    # Make sure the database and table exist before starting
    database.create_table()

    while True:
        clear_screen()
        display_menu()
        option = input("Choose an option: ").strip()

        if option == "1":
            register_screen()
            pause()
        elif option == "2":
            list_screen()
            pause()
        elif option == "3":
            search_screen()
            pause()
        elif option == "4":
            update_status_screen()
            pause()
        elif option == "5":
            move_screen()
            pause()
        elif option == "6":
            statistics_screen()
            pause()
        elif option == "0":
            print("\nGoodbye! 👋")
            break
        else:
            print("\n⚠ Invalid option.")
            pause()


if __name__ == "__main__":
    main()