from bfs import bfs_nearest
from priority_queue import PriorityQueue, EmergencyCall


class Dispatcher:
    def __init__(self, city, fleet):
        self.city = city
        self.fleet = fleet
        self.calls = PriorityQueue()

    def register_call(self, priority, call_type, location):
        call = EmergencyCall(priority, call_type, location)
        self.calls.push(priority, call)
        return call

    def dispatch_next(self):
        """
        Serve the most critical waiting call with the NEAREST free ambulance.
        Returns (success, message). A call is only removed from the queue
        once an ambulance has actually been assigned, so no call is lost.
        """
        if self.calls.is_empty():
            return False, "No pending emergency calls."

        free = self.fleet.free_ambulances()
        if not free:
            return False, "No free ambulance. The call stays in the queue."

        call = self.calls.peek()

        # One BFS from the emergency outwards finds the nearest free ambulance.
        free_locations = {a.location for a in free}
        path, _ = bfs_nearest(self.city, call.location, free_locations)
        if path is None:
            return False, f"No road route from a free ambulance to {call.location}. Call stays in queue."

        # path runs call -> ambulance; the ambulance drives the reverse way
        ambulance = next(a for a in free if a.location == path[-1])
        route = list(reversed(path))
        km = self.city.path_length(route)

        self.calls.pop()
        ambulance.status = "busy"
        ambulance.current_call = call

        message = (
            f"Ambulance {ambulance.ambulance_id} dispatched from {ambulance.location}\n"
            f"Serving: {call}\n"
            f"Route (fewest road segments): {' --> '.join(route)}\n"
            f"Distance: {km} km"
        )
        return True, message

    def complete_trip(self, ambulance_id, location=None):
        ambulance = self.fleet.get(ambulance_id)
        if ambulance is None:
            return False, "Ambulance not found."
        if ambulance.status == "free":
            return False, "This ambulance is already free."

        if location is None:
            location = ambulance.current_call.location
        if not self.city.has_location(location):
            return False, "Invalid location."

        ambulance.location = location
        ambulance.status = "free"
        ambulance.current_call = None
        return True, f"Ambulance {ambulance_id} is free again at {location}."
