import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuration de la page ---
st.set_page_config(page_title="Covid-19 Tracker Europe", layout="wide")

# --- Chargement des données ---
@st.cache_data
def load_data():
    df = pd.read_csv("data.csv")
    df["dateRep"] = pd.to_datetime(df["dateRep"], format="%d/%m/%Y")
    df = df.sort_values("dateRep")
    # On garde uniquement l'Europe
    df = df[df["continentExp"] == "Europe"]
    return df

df = load_data()

# --- Titre ---
st.title("🦠 Covid-19 Tracker — Europe")
st.markdown("Données : [ECDC](https://www.ecdc.europa.eu)")

# --- Filtres ---
col1, col2, col3 = st.columns(3)

with col1:
    pays_disponibles = sorted(df["countriesAndTerritories"].unique())
    pays_choisi = st.selectbox("🌍 Pays :", pays_disponibles)

with col2:
    date_min = df["dateRep"].min().date()
    date_max = df["dateRep"].max().date()
    date_debut = st.date_input("📅 Date de début :", value=date_min, min_value=date_min, max_value=date_max)

with col3:
    date_fin = st.date_input("📅 Date de fin :", value=date_max, min_value=date_min, max_value=date_max)

# --- Filtrage ---
df_pays = df[df["countriesAndTerritories"] == pays_choisi].copy()
df_pays = df_pays[(df_pays["dateRep"].dt.date >= date_debut) & (df_pays["dateRep"].dt.date <= date_fin)]
df_pays["moyenne_7j_cas"] = df_pays["cases"].rolling(7).mean()
df_pays["moyenne_7j_deces"] = df_pays["deaths"].rolling(7).mean()

# --- KPIs ---
st.markdown("---")
k1, k2, k3, k4 = st.columns(4)
k1.metric("🧪 Total cas", f"{df_pays['cases'].sum():,.0f}")
k2.metric("💀 Total décès", f"{df_pays['deaths'].sum():,.0f}")
k3.metric("📈 Pic journalier (cas)", f"{df_pays['cases'].max():,.0f}")
k4.metric("📉 Pic journalier (décès)", f"{df_pays['deaths'].max():,.0f}")

st.markdown("---")

# --- Graphique Cas ---
st.subheader(f"🧪 Nouveaux cas quotidiens — {pays_choisi}")
fig_cas = px.bar(df_pays, x="dateRep", y="cases",
                 labels={"dateRep": "Date", "cases": "Nouveaux cas"},
                 color_discrete_sequence=["#3498db"])
fig_cas.add_scatter(x=df_pays["dateRep"], y=df_pays["moyenne_7j_cas"],
                    mode="lines", name="Moyenne 7 jours",
                    line=dict(color="red", width=2))
fig_cas.update_layout(hovermode="x unified", legend_title="")
st.plotly_chart(fig_cas, use_container_width=True)

# --- Graphique Décès ---
st.subheader(f"💀 Décès quotidiens — {pays_choisi}")
fig_deces = px.bar(df_pays, x="dateRep", y="deaths",
                   labels={"dateRep": "Date", "deaths": "Décès"},
                   color_discrete_sequence=["#e74c3c"])
fig_deces.add_scatter(x=df_pays["dateRep"], y=df_pays["moyenne_7j_deces"],
                      mode="lines", name="Moyenne 7 jours",
                      line=dict(color="black", width=2))
fig_deces.update_layout(hovermode="x unified", legend_title="")
st.plotly_chart(fig_deces, use_container_width=True)

# --- Données brutes ---
with st.expander("📋 Voir les données brutes"):
    st.dataframe(df_pays[["dateRep", "cases", "deaths", "moyenne_7j_cas", "moyenne_7j_deces"]]
                 .sort_values("dateRep", ascending=False)
                 .reset_index(drop=True))