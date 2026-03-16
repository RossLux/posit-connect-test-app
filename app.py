from pathlib import Path
import pandas as pd
from shiny import App, render, ui

app_dir = Path(__file__).parent
data_path = app_dir / "data" / "sample.csv"

df = pd.read_csv(data_path)

app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.input_select("category", "Filter by Category", choices=["All"] + sorted(df["category"].unique().tolist())),
        ui.output_text("data_path_info"),
    ),
    ui.card(
        ui.card_header("Data from Disk"),
        ui.output_data_frame("table"),
    ),
    title="Posit Connect Data Access Test",
)


def server(input, output, session):
    @render.text
    def data_path_info():
        return f"Reading from: {data_path}\nFile exists: {data_path.exists()}"

    @render.data_frame
    def table():
        if input.category() == "All":
            return df
        return df[df["category"] == input.category()]


app = App(app_ui, server)
