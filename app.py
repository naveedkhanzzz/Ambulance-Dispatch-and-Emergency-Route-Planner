from flask import Flask, render_template_string, request, redirect, url_for
from graph import build_ballari_map
from ambulance import build_default_fleet
from dispatcher import Dispatcher

PRIORITY_NAMES = {1: "Critical (Heart Attack)", 2: "High (Fire Accident)",
                  3: "Medium (Road Accident)", 4: "Low (Minor Injury)"}

# One shared system state for the whole web app (same logic as main.py)
city = build_ballari_map()
fleet = build_default_fleet()
dispatcher = Dispatcher(city, fleet)
state = {"message": ""}

app = Flask(__name__)

PAGE = """
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Ambulance Dispatch</title>
<style>
  body { font-family: Arial, sans-serif; margin: 24px; background: #f5f7fa; color: #222; }
  h1 { color: #b00020; }
  h3 { margin-top: 0; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .card { background: #fff; border-radius: 8px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,.1); margin-bottom: 16px; }
  table { border-collapse: collapse; width: 100%; }
  td, th { border-bottom: 1px solid #eee; padding: 6px; text-align: left; font-size: 14px; }
  .busy { color: #b00020; font-weight: bold; }
  .free { color: #1b7f3b; font-weight: bold; }
  .msg { white-space: pre-line; background: #fff8e1; padding: 12px; border-left: 4px solid #f9a825; border-radius: 4px; margin-bottom: 16px; }
  button { background: #b00020; color: #fff; border: 0; padding: 8px 14px; border-radius: 4px; cursor: pointer; margin-top: 6px; }
  select, input { padding: 6px; margin: 4px 0; width: 100%; box-sizing: border-box; }
  .note { color: #666; font-size: 13px; }
</style>
</head>
<body>
<h1>Ambulance Dispatch System</h1>
<p class="note">Emergency Route Planner: Graph + BFS + Priority Queue</p>

{% if message %}<div class="msg">{{ message }}</div>{% endif %}

<div class="grid">
  <div class="card">
    <h3>1. Register Emergency</h3>
    <form method="post" action="/register">
      <label>Priority</label>
      <select name="priority">
        {% for level, name in priorities.items() %}
        <option value="{{ level }}">{{ level }} - {{ name }}</option>
        {% endfor %}
      </select>
      <label>Emergency type</label>
      <input name="call_type" placeholder="e.g. Road Accident" required>
      <label>Location</label>
      <select name="location">
        {% for loc in locations %}<option>{{ loc }}</option>{% endfor %}
      </select>
      <button type="submit">Add call</button>
    </form>
  </div>

  <div class="card">
    <h3>2. Dispatch</h3>
    <p class="note">Serves the most critical waiting call with the nearest free ambulance.</p>
    <form method="post" action="/dispatch">
      <button type="submit">Dispatch next call</button>
    </form>

    <h3 style="margin-top:20px;">3. Complete Trip</h3>
    <form method="post" action="/complete">
      <label>Busy ambulance</label>
      <select name="ambulance_id">
        {% for a in fleet if a.status == 'busy' %}<option>{{ a.ambulance_id }}</option>{% endfor %}
      </select>
      <label>Ambulance's current location</label>
      <select name="location">
        <option value="">At call location</option>
        {% for loc in locations %}<option>{{ loc }}</option>{% endfor %}
      </select>
      <button type="submit">Mark free</button>
    </form>
  </div>
</div>

<div class="grid">
  <div class="card">
    <h3>Ambulance Fleet</h3>
    <table>
      <tr><th>ID</th><th>Location</th><th>Status</th><th>Serving</th></tr>
      {% for a in fleet %}
      <tr>
        <td>{{ a.ambulance_id }}</td>
        <td>{{ a.location }}</td>
        <td class="{{ 'free' if a.status == 'free' else 'busy' }}">{{ a.status }}</td>
        <td>{% if a.current_call %}{{ a.current_call.call_type }} at {{ a.current_call.location }}{% else %}-{% endif %}</td>
      </tr>
      {% endfor %}
    </table>
  </div>

  <div class="card">
    <h3>Waiting Calls (serving order)</h3>
    <table>
      <tr><th>#</th><th>Priority</th><th>Type</th><th>Location</th></tr>
      {% for c in waiting %}
      <tr><td>{{ loop.index }}</td><td>{{ c.priority }}</td><td>{{ c.call_type }}</td><td>{{ c.location }}</td></tr>
      {% else %}
      <tr><td colspan="4" class="note">No pending calls.</td></tr>
      {% endfor %}
    </table>
  </div>
</div>

<div class="card">
  <h3>City Road Network</h3>
  <table>
    <tr><th>Place</th><th>Connected to (km)</th></tr>
    {% for place, edges in road_map %}
    <tr>
      <td>{{ place }}</td>
      <td>{% for n, km in edges %}{{ n }} ({{ km }} km){% if not loop.last %}, {% endif %}{% endfor %}</td>
    </tr>
    {% endfor %}
  </table>
</div>
</body>
</html>
"""


@app.route("/")
def home():
    road_map = [(place, edges) for place, edges in city.graph.items()]
    return render_template_string(
        PAGE,
        fleet=fleet.ambulances,
        waiting=dispatcher.calls.items_in_order(),
        locations=sorted(city.graph),
        priorities=PRIORITY_NAMES,
        road_map=road_map,
        message=state["message"],
    )


@app.route("/register", methods=["POST"])
def register():
    try:
        priority = int(request.form.get("priority", ""))
    except ValueError:
        priority = None
    call_type = request.form.get("call_type", "").strip()
    location = request.form.get("location", "").strip()

    if priority not in PRIORITY_NAMES:
        state["message"] = "Invalid priority. Choose between 1 and 4."
    elif not call_type:
        state["message"] = "Emergency type cannot be empty."
    elif not city.has_location(location):
        state["message"] = "Location not found in city map."
    else:
        call = dispatcher.register_call(priority, call_type, location)
        state["message"] = f"Emergency added: {call}"
    return redirect(url_for("home"))


@app.route("/dispatch", methods=["POST"])
def dispatch():
    ok, message = dispatcher.dispatch_next()
    state["message"] = message
    return redirect(url_for("home"))


@app.route("/complete", methods=["POST"])
def complete():
    ambulance_id = request.form.get("ambulance_id", "").strip()
    location = request.form.get("location", "").strip() or None
    ok, message = dispatcher.complete_trip(ambulance_id, location)
    state["message"] = message
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
