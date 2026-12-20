class Ambulance:
    def __init__(self, ambulance_id, location):
        self.ambulance_id = ambulance_id
        self.location = location
        self.status = "free"          # "free" or "busy"
        self.current_call = None      # the EmergencyCall being served

    def __str__(self):
        text = f"Ambulance {self.ambulance_id} | Location: {self.location} | Status: {self.status}"
        if self.current_call:
            text += f" | Serving: {self.current_call.call_type} at {self.current_call.location}"
        return text


class AmbulanceFleet:
    def __init__(self):
        self.ambulances = []

    def add_ambulance(self, ambulance_id, location):
        ambulance = Ambulance(ambulance_id, location)
        self.ambulances.append(ambulance)
        return ambulance

    def get(self, ambulance_id):
        for ambulance in self.ambulances:
            if ambulance.ambulance_id == ambulance_id:
                return ambulance
        return None

    def free_ambulances(self):
        return [a for a in self.ambulances if a.status == "free"]

    def show_fleet(self):
        print("\n--- Ambulance Fleet ---")
        for ambulance in self.ambulances:
            print(ambulance)
        print()


def build_default_fleet():
    fleet = AmbulanceFleet()
    fleet.add_ambulance("A1", "Civil Hospital")
    fleet.add_ambulance("A2", "VIMS Hospital")
    fleet.add_ambulance("A3", "Gandhinagar")
    return fleet
