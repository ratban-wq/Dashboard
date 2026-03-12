import pandas as pd
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
from pptx import Presentation
import base64
import io

# -----------------------------
# FILE READER (Excel / CSV / PDF)
# -----------------------------

def read_file(path):

    if path.endswith(".xlsx") or path.endswith(".xls"):
        df = pd.read_excel(path)

    elif path.endswith(".csv"):
        df = pd.read_csv(path)

    elif path.endswith(".pdf"):
        import tabula
        tables = tabula.read_pdf(path, pages="all")
        df = tables[0]

    else:
        raise Exception("Unsupported file")

    return df


# -----------------------------
# AUTO KPI DETECTION
# -----------------------------

def get_kpis(df):

    numeric_cols = df.select_dtypes(include="number").columns

    kpis = {}

    for col in numeric_cols:

        kpis[col + "_sum"] = df[col].sum()
        kpis[col + "_avg"] = df[col].mean()
        kpis[col + "_max"] = df[col].max()

    return kpis


# -----------------------------
# LOAD DATA
# -----------------------------

df = read_file("data.xlsx")

kpis = get_kpis(df)

num_cols = df.select_dtypes(include="number").columns
cat_cols = df.select_dtypes(include="object").columns


# -----------------------------
# DASH APP
# -----------------------------

app = dash.Dash(__name__)

app.layout = html.Div(

    style={"backgroundColor": "#111", "color": "white"},

    children=[

        html.H1("AUTO DASHBOARD", style={"textAlign": "center"}),

        # SLICER
        dcc.Dropdown(
            id="filter",
            options=[{"label": c, "value": c} for c in cat_cols],
            multi=True
        ),

        html.Div(id="kpi-box"),

        dcc.Graph(id="bar"),
        dcc.Graph(id="line"),
        dcc.Graph(id="pie"),
        dcc.Graph(id="scatter"),

        html.Button("Download Image", id="btn_img"),
        html.Button("Download PPTX", id="btn_ppt"),

    ]
)


# -----------------------------
# CALLBACK
# -----------------------------

@app.callback(

    Output("bar", "figure"),
    Output("line", "figure"),
    Output("pie", "figure"),
    Output("scatter", "figure"),

    Input("filter", "value")

)

def update(val):

    dff = df

    x = cat_cols[0]
    y = num_cols[0]

    fig1 = px.bar(dff, x=x, y=y, template="plotly_dark")
    fig2 = px.line(dff, x=x, y=y, template="plotly_dark")
    fig3 = px.pie(dff, names=x, values=y)
    fig4 = px.scatter(dff, x=y, y=num_cols[1])

    return fig1, fig2, fig3, fig4


# -----------------------------
# EXPORT PPTX
# -----------------------------

def export_ppt():

    prs = Presentation()

    slide = prs.slides.add_slide(prs.slide_layouts[5])

    slide.shapes.title.text = "Dashboard"

    prs.save("dashboard.pptx")


# -----------------------------
# RUN
# -----------------------------

if __name__ == "__main__":
    app.run(debug=True)