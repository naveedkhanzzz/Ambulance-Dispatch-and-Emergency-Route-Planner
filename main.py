from graph import build_ballari_map
from ambulance import build_default_fleet
from dispatcher import Dispatcher

PRIORITY_NAMES = {1: "Critical (Heart Attack)", 2: "High (Fire Accident)",
                  3: "Medium (Road Accident)", 4: "Low (Minor Injury)"}


def show_menu():
    print("\n========== AMBULANCE DISPATCH SYSTEM ==========")
    print("1. Register Emergency Call")
    print("2. Dispatch Ambulance (serve most critical call)")
    print("3. Complete Ambulance Trip")
    print("4. Show Ambulance Fleet")
    print("5. Show City Road Map")
    print("6. Show Waiting Calls")
    print("0. Exit")
    print("===============================================")


def ask_location(dispatcher, prompt):
    while True:
        location = input(prompt).strip()
        if dispatcher.city.has_location(location):
            return location
        print("Location not found in city map. Choose one from the road map (option 5).")


def register_emergency(dispatcher):
    print("\n--- Register Emergency ---")
    for level, name in PRIORITY_NAMES.items():
        print(f"{level} - {name}")

    try:
        priority = int(input("\nEnter emergency priority (1-4): "))
    except ValueError:
        print("Please enter a valid number.")
        return
    if priority not in PRIORITY_NAMES:
        print("Invalid priority! Choose between 1 and 4.")
        return

    call_type = input("Enter emergency type: ").strip()
    if not call_type:
        print("Emergency type cannot be empty.")
        return

    location = ask_location(dispatcher, "Enter emergency location: ")
    call = dispatcher.register_call(priority, call_type, location)
    print(f"Emergency added: {call}")


def dispatch_ambulance(dispatcher):
    print("\n--- Ambulance Dispatch ---")
    ok, message = dispatcher.dispatch_next()
    print(message)


def complete_trip(dispatcher):
    print("\n--- Complete Ambulance Trip ---")
    dispatcher.fleet.show_fleet()
    ambulance_id = input("Enter ambulance ID: ").strip()
    ambulance = dispatcher.fleet.get(ambulance_id)
    if ambulance is None:
        print("Ambulance not found.")
        return
    if ambulance.status == "free":
        print("This ambulance is already free.")
        return

    default = ambulance.current_call.location
    text = input(f"Enter ambulance's current location (Enter = {default}): ").strip()
    location = text or default
    if not dispatcher.city.has_location(location):
        print("Invalid location!")
        return

    ok, message = dispatcher.complete_trip(ambulance_id, location)
    print(message)


def show_waiting(dispatcher):
    print("\n--- Waiting Calls (in serving order) ---")
    calls = dispatcher.calls.items_in_order()
    if not calls:
        print("No pending calls.")
    for call in calls:
        print(call)
    print()


def main():
    city = build_ballari_map()
    fleet = build_default_fleet()
    dispatcher = Dispatcher(city, fleet)

    print("\n===============================================")
    print("       AMBULANCE DISPATCH SYSTEM")
    print("          Emergency Route Planner")
    print("===============================================")
    print("\nSystem initialized successfully!")
    fleet.show_fleet()

    while True:
        show_menu()
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_emergency(dispatcher)
        elif choice == "2":
            dispatch_ambulance(dispatcher)
        elif choice == "3":
            complete_trip(dispatcher)
        elif choice == "4":
            fleet.show_fleet()
        elif choice == "5":
            city.show_map()
        elif choice == "6":
            show_waiting(dispatcher)
        elif choice == "0":
            print("\nThank you for using Ambulance Dispatch System!")
            break
        else:
            print("Invalid choice! Please select a valid option.")


if __name__ == "__main__":
    main()
