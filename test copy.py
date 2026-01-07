from nicegui import ui
import pandas as pd
import numpy as np

# Convert 0..1 value to a hex color between white and a green tone
def value_to_hex_color(v: float, low=(255,255,255), high=(92,184,92)) -> str:
    v = float(v)
    v = max(0.0, min(1.0, v))
    r = round(low[0] * (1 - v) + high[0] * v)
    g = round(low[1] * (1 - v) + high[1] * v)
    b = round(low[2] * (1 - v) + high[2] * v)
    return f"#{r:02x}{g:02x}{b:02x}"

# Pick black/white text so values remain readable on colored background
def text_color_for_bg(hex_color: str) -> str:
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    return '#000000' if lum > 186 else '#ffffff'

# Render a pandas DataFrame to an HTML table where numeric "value" columns
# in the range [0,1] get a background color representing their magnitude.
def df_to_html_table(df: pd.DataFrame, value_cols=None) -> str:
    if value_cols is None:
        # default: any column starting with 'value' (case-insensitive)
        value_cols = [c for c in df.columns if c.lower().startswith('value')]

    header = '<tr>' + ''.join(f'<th>{col}</th>' for col in df.columns) + '</tr>'
    rows_html = []

    for _, row in df.iterrows():
        cells = []
        for col in df.columns:
            val = row[col]
            if col in value_cols and pd.notnull(val):
                color = value_to_hex_color(val)
                text_color = text_color_for_bg(color)
                cells.append(
                    f'<td style="background:{color}; color:{text_color}; text-align:center; padding:6px;">{val:.3f}</td>'
                )
            else:
                cells.append(f'<td style="padding:6px;">{row[col]}</td>')
        rows_html.append('<tr>' + ''.join(cells) + '</tr>')

    table_style = '''
    <style>
    .df-table { border-collapse: collapse; width: 100%; font-family: Arial, Helvetica, sans-serif; }
    .df-table th, .df-table td { border: 1px solid #ddd; }
    .df-table th { background: #f4f4f4; padding:8px; text-align:center; }
    </style>
    '''

    html = table_style + f'<table class="df-table">{header}{"".join(rows_html)}</table>'
    return html


if __name__ in {'__main__', '__mp_main__'}:
    # Example DataFrame — replace this with your DataFrame as needed
    df = pd.DataFrame({
        'Name': ['A', 'B', 'C', 'D'],
        'valuea': np.random.rand(4),
        'valueb': np.random.rand(4),
        'valuec': np.random.rand(4),
    })

    ui.label('DataFrame with colored cells (0-1 gradient)')

    # create the table HTML component so we can update it later
    table_html = ui.html(df_to_html_table(df), sanitize=False)

    # callback to refresh values and update the table
    def refresh_table():
        df['valuea'] = np.random.rand(len(df))
        df['valueb'] = np.random.rand(len(df))
        df['valuec'] = np.random.rand(len(df))
        # update the HTML component in-place
        table_html.content = df_to_html_table(df)

    ui.row()
    ui.button('Refresh', on_click=lambda _: refresh_table())

    # Run NiceGUI at http://localhost:8080
    ui.run()
