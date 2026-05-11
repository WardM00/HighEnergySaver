import random
import dash
from dash import Dash, html, dcc, Input, Output, State, ALL
import plotly.express as px

# -----------------------
# CONFIG
# -----------------------
TOTAL_LEVELS = 3
NODES_PER_LEVEL = 100
THRESHOLD = 0.002

# -----------------------
# DATA MODEL
# -----------------------
levels = {}

for lvl in range(1, TOTAL_LEVELS + 1):
    levels[lvl] = []
    for i in range(NODES_PER_LEVEL):
        levels[lvl].append({
            "id": f"L{lvl}-N{i}",
            "power": random.uniform(0, 0.02),
            "active": True
        })

manual_override_enabled = True

# -----------------------
# APP INIT
# -----------------------
app = Dash(__name__)

# -----------------------
# SIDEBAR
# -----------------------
sidebar = html.Div([
    html.H2("⚡ ENERGY", style={"color": "white"}),

    html.Label("Level", style={"color": "white"}),
    dcc.Dropdown(
        id="level-dropdown",
        options=[{"label": f"Level {i}", "value": i} for i in levels.keys()],
        value=1,
        clearable=False
    ),

    html.Br(),

    html.Label("Filter", style={"color": "white"}),
    dcc.Dropdown(
        id="filter-dropdown",
        options=[
            {"label": "All", "value": "all"},
            {"label": "Active", "value": "active"},
            {"label": "Inactive", "value": "inactive"},
        ],
        value="all",
        clearable=False
    ),

    html.Br(),

    html.Label("Override", style={"color": "white"}),
    dcc.Checklist(
        id="override-toggle",
        options=[{"label": "Enable", "value": "on"}],
        value=["on"]
    )

], style={
    "width": "18%",
    "backgroundColor": "#111",
    "padding": "20px",
    "height": "100vh",
    "position": "fixed"
})

# -----------------------
# NODE GRID
# -----------------------
def generate_nodes(level, filter_type):
    nodes = levels[level]

    filtered = []
    for n in nodes:
        if filter_type == "active" and not n["active"]:
            continue
        if filter_type == "inactive" and n["active"]:
            continue
        filtered.append(n)

    cards = []

    for n in filtered:
        color = "#00ff88" if n["active"] else "#ff4444"

        cards.append(
            html.Div([
                html.Div(n["id"], style={"fontSize": "9px"}),
                html.Div(f"{n['power']:.3f}", style={"fontSize": "9px"}),

                html.Button(
                    "ON" if n["active"] else "OFF",
                    id={"type": "node-btn", "index": n["id"]},
                    n_clicks=0,
                    style={
                        "backgroundColor": color,
                        "color": "black",
                        "border": "none",
                        "fontSize": "9px",
                        "padding": "2px",
                        "width": "100%"
                    }
                )

            ], style={
                "border": f"1px solid {color}",
                "margin": "3px",
                "padding": "4px",
                "width": "60px",
                "display": "inline-block",
                "textAlign": "center",
                "backgroundColor": "#1a1a1a",
                "color": "white"
            })
        )

    return cards

# -----------------------
# LAYOUT
# -----------------------
app.layout = html.Div([

    sidebar,

    html.Div([
        html.H3("Energy Dashboard", style={"color": "white"}),

        html.Div(id="node-grid"),

        html.Br(),

        dcc.Graph(id="pie-chart"),

        html.Div(id="energy-saved", style={
            "color": "white",
            "fontSize": "18px"
        })

    ], style={
        "marginLeft": "20%",
        "padding": "20px",
        "backgroundColor": "#000",
        "minHeight": "100vh"
    })
])

# -----------------------
# MAIN UPDATE CALLBACK
# -----------------------
@app.callback(
    Output("node-grid", "children"),
    Output("pie-chart", "figure"),
    Output("energy-saved", "children"),
    Input("level-dropdown", "value"),
    Input("filter-dropdown", "value"),
    Input("override-toggle", "value")
)
def update_dashboard(level, filter_type, override):

    global manual_override_enabled
    manual_override_enabled = "on" in override

    nodes = levels[level]

    total_power = 0
    max_possible = 0.02 * len(nodes)

    for n in nodes:
        n["power"] = random.uniform(0, 0.02)

        if n["power"] < THRESHOLD:
            n["power"] = 0
            n["active"] = False
        else:
            n["active"] = True

        total_power += n["power"]

    inactive_power = max_possible - total_power

    fig = px.pie(
        names=["Active", "Inactive"],
        values=[total_power, inactive_power]
    )

    saved_pct = (inactive_power / max_possible) * 100

    return generate_nodes(level, filter_type), fig, f"Energy Saved: {saved_pct:.2f}%"

# -----------------------
# NODE TOGGLE CALLBACK
# -----------------------
@app.callback(
    Output("node-grid", "children", allow_duplicate=True),
    Input({"type": "node-btn", "index": ALL}, "n_clicks"),
    State("level-dropdown", "value"),
    State("filter-dropdown", "value"),
    prevent_initial_call=True
)
def toggle_nodes(n_clicks_list, level, filter_type):

    if not manual_override_enabled:
        return generate_nodes(level, filter_type)

    ctx = dash.callback_context

    if not ctx.triggered:
        return generate_nodes(level, filter_type)

    triggered_id = ctx.triggered[0]["prop_id"]

    node_id = triggered_id.split('"index":"')[1].split('"')[0]

    for n in levels[level]:
        if n["id"] == node_id:
            if n["active"]:
                n["active"] = False
                n["power"] = 0
            else:
                n["active"] = True
                n["power"] = 0.02

    return generate_nodes(level, filter_type)

# -----------------------
# RUN
# -----------------------
if __name__ == "__main__":
    app.run(debug=True)