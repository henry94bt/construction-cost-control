"""Panel de control de costes. Datos ficticios."""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts"))

import analisis  # noqa: E402

st.set_page_config(page_title="Control de costes de obra", layout="wide")
st.title("Control de costes de obra")
st.info("Datos ficticios: ninguna empresa, obra ni cifra es real.")

euros = lambda nombre: st.column_config.NumberColumn(nombre, format="localized", step=1)  # noqa: E731
COLUMNAS = {
    "obra": "Obra",
    "obras": "Obras",
    "isla": "Isla",
    "tipo": "Tipo",
    "estado": "Estado",
    "presupuesto": euros("Presupuesto (€)"),
    "coste_previsto": euros("Coste previsto (€)"),
    "desvio_eur": euros("Desvío (€)"),
    "desvio_pct": st.column_config.NumberColumn("Desvío (%)", format="%.1f"),
}

obras = pd.read_csv(RAIZ / "data" / "obras.csv")
islas = st.sidebar.multiselect("Isla", sorted(obras.isla.unique()), default=sorted(obras.isla.unique()))
tipos = st.sidebar.multiselect("Tipo de obra", sorted(obras.tipo.unique()), default=sorted(obras.tipo.unique()))
umbral = st.sidebar.slider("Avisar a partir de este desvío (%)", 5, 50, int(analisis.UMBRAL))

filtradas = obras[obras.isla.isin(islas) & obras.tipo.isin(tipos)]
if filtradas.empty:
    st.warning("Ninguna obra cumple los filtros.")
    st.stop()

con = analisis.conectar(filtradas)
prevision = con.execute("FROM obras_prevision").df()
avisos = analisis.alertas(con, umbral)
desvio = prevision.coste_previsto.sum() - prevision.presupuesto.sum()

a, b, c = st.columns(3)
a.metric("Presupuesto", f"{prevision.presupuesto.sum() / 1e6:.1f} M€")
b.metric(
    "Desvío previsto", f"{desvio / 1e6:+.1f} M€", f"{100 * desvio / prevision.presupuesto.sum():+.1f} %", delta_color="inverse"
)
c.metric("Obras en alerta", f"{len(avisos)} de {len(prevision)}")

prevision["alerta"] = prevision.desvio_pct.gt(umbral).map({True: "En alerta", False: "Dentro del umbral"})
fig = px.bar(
    prevision.sort_values("desvio_eur"),
    x="desvio_eur",
    y="obra",
    color="alerta",
    orientation="h",
    height=max(320, 21 * len(prevision)),
    color_discrete_map={"En alerta": "#c2410c", "Dentro del umbral": "#94a3b8"},
    hover_data=["isla", "tipo", "estado", "desvio_pct"],
    labels={"desvio_eur": "Desvío previsto (€)", "obra": "", "alerta": ""},
)
fig.update_layout(
    yaxis={"categoryorder": "total ascending", "dtick": 1}, legend={"orientation": "h", "y": 1, "yanchor": "bottom"}
)
st.subheader("Cuánto se desviará cada obra")
st.plotly_chart(fig)

st.subheader("Obras en alerta")
st.dataframe(avisos, hide_index=True, column_config=COLUMNAS)
st.subheader("Por isla")
st.dataframe(analisis.por_isla(con), hide_index=True, column_config=COLUMNAS)
st.download_button("Descargar alertas (CSV)", avisos.to_csv(index=False).encode("utf-8"), "alertas.csv", "text/csv")
