"""Run with `python app.py`. Optional Mongo: set MONGO_URI, MONGO_DATABASE, MONGO_COLLECTION."""
import os
from pathlib import Path
from shelter.demo_data import ANIMALS
from shelter.filters import AnimalFilters, FilterValidationError
from shelter.presets import PresetStore
from shelter.repository import MemoryAnimalRepository, MongoAnimalRepository
from shelter.service import AnimalService


def create_service():
    uri = os.getenv("MONGO_URI")
    if uri:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        db = os.getenv("MONGO_DATABASE", "aac")
        collection = os.getenv("MONGO_COLLECTION", "animals")
        return AnimalService(MongoAnimalRepository(client[db][collection]))
    return AnimalService(MemoryAnimalRepository(ANIMALS))


def create_app(service=None, preset_store=None):
    from dash import Dash, Input, Output, State, ctx, dcc, html, dash_table
    import plotly.express as px
    import plotly.graph_objects as go
    service = service or create_service()
    preset_store = preset_store or PresetStore(Path(os.getenv("PRESET_PATH", "local_presets.json")))
    app = Dash(__name__)
    app.title = "Animal Shelter Search"
    def options():
        try:
            return [{"label": name, "value": name} for name in sorted(preset_store.load())]
        except ValueError:
            return []
    cols = ["animal_id", "name", "animal_type", "breed", "sex_upon_outcome", "age_upon_outcome_in_weeks"]
    app.layout = html.Main([
        html.H1("Animal Shelter Rescue Dashboard"),
        html.P("Filter shelter records and save commonly used rescue searches. Demo mode uses synthetic data."),
        html.Div([
            html.Label("Breed contains"), dcc.Input(id="breed", placeholder="e.g., Labrador", debounce=True),
            html.Label("Animal type"), dcc.Dropdown(id="animal-type", options=[{"label": x, "value": x} for x in ["Dog", "Cat", "Bird", "Other"]], placeholder="Any"),
            html.Label("Sex upon outcome"), dcc.Dropdown(id="sex", options=[{"label": s, "value": s} for s in ["Intact Male", "Neutered Male", "Intact Female", "Spayed Female", "Unknown"]], placeholder="Any"),
            html.Label("Minimum age (weeks)"), dcc.Input(id="min-age", type="number", min=0, step=1),
            html.Label("Maximum age (weeks)"), dcc.Input(id="max-age", type="number", min=0, step=1),
            html.Button("Search", id="search", n_clicks=0),
        ], style={"display":"grid", "gap":"8px", "maxWidth":"500px", "marginBottom":"20px"}),
        html.Div([
            html.Label("Preset name"), dcc.Input(id="preset-name", maxLength=40, placeholder="e.g., Labrador rescue"),
            html.Button("Save current filters", id="save", n_clicks=0),
            html.Label("Load saved preset"), dcc.Dropdown(id="presets", options=options(), placeholder="Choose a preset"),
            html.Button("Load preset", id="load", n_clicks=0),
            html.Div(id="preset-status", role="status"),
        ], style={"display":"grid", "gap":"8px", "maxWidth":"500px"}),
        html.P(id="result-status", role="status"),
        dash_table.DataTable(id="table", columns=[{"name":c.replace("_", " ").title(), "id":c} for c in cols], page_size=10, sort_action="native", style_table={"overflowX":"auto"}),
        dcc.Graph(id="map"),
    ], style={"maxWidth":"1100px", "margin":"auto", "fontFamily":"Arial, sans-serif", "padding":"24px"})

    @app.callback(Output("breed","value"), Output("animal-type","value"), Output("sex","value"),
                  Output("min-age","value"), Output("max-age","value"), Output("preset-status","children"),
                  Output("presets","options"), Input("save","n_clicks"), Input("load","n_clicks"),
                  State("preset-name","value"), State("presets","value"),
                  State("breed","value"), State("animal-type","value"), State("sex","value"),
                  State("min-age","value"), State("max-age","value"), prevent_initial_call=True)
    def manage_presets(_save, _load, name, selected, breed, animal_type, sex, minimum, maximum):
        from dash import no_update
        unchanged = (no_update,) * 5
        try:
            if ctx.triggered_id == "save":
                criteria = AnimalFilters.from_values(breed, animal_type, sex, minimum, maximum)
                preset_store.save(name, criteria)
                return (*unchanged, f"Saved preset '{name.strip()}'.", options())
            if ctx.triggered_id == "load":
                criteria = preset_store.get(selected)
                return (criteria.breed, criteria.animal_type or None, criteria.sex_upon_outcome or None,
                        criteria.min_age_weeks, criteria.max_age_weeks, "Preset loaded. Select Search to run it.", options())
        except (FilterValidationError, ValueError, OSError) as exc:
            return (*unchanged, str(exc), options())
        return (*unchanged, "", options())

    @app.callback(Output("table","data"), Output("map","figure"), Output("result-status","children"),
                  Input("search","n_clicks"), State("breed","value"), State("animal-type","value"),
                  State("sex","value"), State("min-age","value"), State("max-age","value"))
    def refresh(_click, breed, animal_type, sex, minimum, maximum):
        result = service.search(breed=breed, animal_type=animal_type, sex_upon_outcome=sex,
                                min_age_weeks=minimum, max_age_weeks=maximum)
        mappable = [r for r in result.rows if isinstance(r.get("location_lat"), (int, float)) and isinstance(r.get("location_long"), (int, float))
                    and -90 <= r["location_lat"] <= 90 and -180 <= r["location_long"] <= 180]
        if mappable:
            fig = px.scatter_map(mappable, lat="location_lat", lon="location_long", hover_name="name",
                                 hover_data=["breed"], zoom=9, height=420)
            fig.update_layout(map_style="open-street-map", margin={"l":0,"r":0,"t":0,"b":0})
        else:
            fig = go.Figure()
            fig.update_layout(title="No mapped locations for these results", height=300)
        return result.rows, fig, result.message
    return app


if __name__ == "__main__":
    create_app().run(debug=False, host="127.0.0.1", port=8050)
