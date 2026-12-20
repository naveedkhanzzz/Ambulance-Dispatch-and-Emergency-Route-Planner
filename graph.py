class CityGraph:
    """Road network: places are nodes, roads are weighted undirected edges."""

    def __init__(self):
        self.graph = {}      # place -> list of (neighbour, km)
        self.lengths = {}    # (place, neighbour) -> km, for quick route-length lookup

    def add_location(self, name):
        if name not in self.graph:
            self.graph[name] = []

    def add_road(self, place1, place2, km):
        self.add_location(place1)
        self.add_location(place2)
        self.graph[place1].append((place2, km))
        self.graph[place2].append((place1, km))
        self.lengths[(place1, place2)] = km
        self.lengths[(place2, place1)] = km

    def has_location(self, name):
        return name in self.graph

    def path_length(self, path):
        """Real road distance (km) along a list of places."""
        return sum(self.lengths[(a, b)] for a, b in zip(path, path[1:]))

    def show_map(self):
        print("\n--- Ballari City Road Map ---")
        for location, roads in self.graph.items():
            roads_text = ", ".join(f"{name} ({km} km)" for name, km in roads)
            print(f"{location} --> {roads_text}")
        print()


def build_ballari_map():
    """The single place where the city's roads are defined."""
    city = CityGraph()
    roads = [
        ("Civil Hospital", "Campco Circle", 2),
        ("Civil Hospital", "Railway Station", 3),
        ("Campco Circle", "Bus Stand", 1),
        ("Campco Circle", "Gandhinagar", 2),
        ("Bus Stand", "Market Area", 1),
        ("Bus Stand", "Hosapete Road Junction", 4),
        ("Railway Station", "Gandhinagar", 2),
        ("Gandhinagar", "Vijayanagar Colony", 3),
        ("Vijayanagar Colony", "VIMS Hospital", 2),
        ("VIMS Hospital", "Hosapete Road Junction", 3),
        ("Ballari Fort", "Campco Circle", 3),
        ("Ballari Fort", "Market Area", 2),
    ]
    for place1, place2, km in roads:
        city.add_road(place1, place2, km)
    return city
