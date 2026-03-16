from pathlib import Path
import pandas as pd
from shiny import App, reactive, render, ui

app_ui = ui.page_sidebar(
    ui.sidebar(
        ui.input_text("file_path", "Absolute path to CSV file", placeholder="/path/to/file.csv"),
        ui.input_action_button("load", "Load File"),
        ui.hr(),
        ui.input_text("save_path", "Save As (absolute path)", placeholder="/path/to/output.csv"),
        ui.input_action_button("save", "Save File"),
        ui.hr(),
        ui.output_text("status"),
    ),
    ui.card(
        ui.card_header("Data from File"),
        ui.output_data_frame("table"),
    ),
    title="Posit Connect Data Access Test",
)


def server(input, output, session):
    data = reactive.value(None)

    @reactive.effect
    @reactive.event(input.load)
    def load_file():
        path = Path(input.file_path().strip())
        if not path.is_file():
            data.set(None)
            return
        try:
            data.set(pd.read_csv(path))
        except Exception:
            data.set(None)

    @reactive.effect
    @reactive.event(input.save)
    def save_file():
        df = data()
        save_path = input.save_path().strip()
        if df is None or not save_path:
            return
        try:
            Path(save_path).parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(save_path, index=False)
        except Exception:
            pass

    @render.text
    def status():
        # Re-read on load
        input.load()
        # Re-read on save
        input.save()

        path_str = input.file_path().strip()
        if not path_str:
            return "Enter a file path and click Load File"
        path = Path(path_str)
        df = data()
        if df is None:
            if path_str and not path.is_file():
                return f"File not found: {path}"
            return "Click Load File to read the data"
        return f"Loaded {len(df)} rows from {path}"

    @render.data_frame
    def table():
        df = data()
        if df is None:
            return pd.DataFrame()
        return render.DataGrid(df, editable=True)

    @table.set_patch_fn
    def update_data(*, patch):
        df = data()
        col = df.columns[patch["column_index"]]
        dtype = df[col].dtype
        try:
            val = dtype.type(patch["value"])
        except (ValueError, TypeError):
            val = patch["value"]
        df.iloc[patch["row_index"], patch["column_index"]] = val
        data.set(df.copy())
        return df


app = App(app_ui, server)
