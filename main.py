import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px



st.set_page_config(
    page_title="Dashboard interactif",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Dashboard interactif automatique")
st.write("Application Streamlit avec détection automatique des types de variables.")



def generate_sample_data():
    np.random.seed(42)

    data = pd.DataFrame({
        "Date": pd.date_range(start="2026-01-01", periods=100, freq="D"),
        "Ville": np.random.choice(["Casablanca", "Rabat", "Fès", "Marrakech"], 100),
        "Produit": np.random.choice(["Produit A", "Produit B", "Produit C"], 100),
        "Catégorie": np.random.choice(["Textile", "Agro", "Tech", "Logistique"], 100),
        "Client": np.random.choice(["Client 1", "Client 2", "Client 3", "Client 4"], 100),
        "Quantité": np.random.randint(1, 100, 100),
        "Prix": np.round(np.random.uniform(50, 500, 100), 2),
        "Chiffre_Affaires": np.round(np.random.uniform(1000, 20000, 100), 2),
        "Coût": np.round(np.random.uniform(500, 10000, 100), 2),
        "Bénéfice": np.round(np.random.uniform(100, 8000, 100), 2),
        "Note_Client": np.round(np.random.uniform(1, 5, 100), 1),
        "Délai_Livraison": np.random.randint(1, 15, 100),
        "Stock": np.random.randint(10, 500, 100),
        "Remise": np.round(np.random.uniform(0, 30, 100), 2),
        "Âge_Client": np.random.randint(18, 65, 100),
        "Satisfaction": np.random.choice(["Faible", "Moyenne", "Bonne", "Excellente"], 100),
        "Mode_Paiement": np.random.choice(["Carte", "Cash", "Virement"], 100),
        "Région": np.random.choice(["Nord", "Sud", "Est", "Ouest", "Centre"], 100),
        "Vendeur": np.random.choice(["Vendeur 1", "Vendeur 2", "Vendeur 3"], 100),
        "Statut": np.random.choice(["Validée", "En attente", "Annulée"], 100)
    })

    return data



def detect_column_types(df):
    quantitative = []
    qualitative = []
    dates = []

    for col in df.columns:
        # Essayer de convertir en date
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            dates.append(col)

        elif pd.api.types.is_numeric_dtype(df[col]):
            quantitative.append(col)

        else:

            try:
                converted = pd.to_datetime(df[col], errors="coerce")
                if converted.notna().sum() > len(df) * 0.7:
                    df[col] = converted
                    dates.append(col)
                else:
                    qualitative.append(col)
            except:
                qualitative.append(col)

    return quantitative, qualitative, dates



def recommend_chart(x_col, y_col, quantitative, qualitative, dates):
    if x_col in dates:
        return "Line chart"

    if y_col == "Aucune":
        if x_col in qualitative:
            return "Bar chart"
        elif x_col in quantitative:
            return "Histogramme"
        elif x_col in dates:
            return "Line chart"

    else:
        if x_col in quantitative and y_col in quantitative:
            return "Scatter plot"

        elif (x_col in qualitative and y_col in quantitative) or (x_col in quantitative and y_col in qualitative):
            return "Boxplot"

        elif x_col in dates or y_col in dates:
            return "Line chart"

    return "Bar chart"



st.sidebar.header("📁 Données")

uploaded_file = st.sidebar.file_uploader(
    "Importer un fichier CSV ou Excel",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
else:
    df = generate_sample_data()

st.subheader("Aperçu des données")
st.dataframe(df.head())

st.info(f"Nombre de lignes : {df.shape[0]} | Nombre de colonnes : {df.shape[1]}")



quantitative_cols, qualitative_cols, date_cols = detect_column_types(df)

with st.expander("🔍 Types de variables détectés"):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### Variables quantitatives")
        st.write(quantitative_cols)

    with col2:
        st.markdown("### Variables qualitatives")
        st.write(qualitative_cols)

    with col3:
        st.markdown("### Variables dates")
        st.write(date_cols)



st.sidebar.header("🔎 Filtre simple")

df_filtered = df.copy()

if qualitative_cols:
    filter_col = st.sidebar.selectbox(
        "Choisir une colonne qualitative pour filtrer",
        qualitative_cols
    )

    filter_values = st.sidebar.multiselect(
        "Choisir les valeurs",
        options=df[filter_col].unique(),
        default=df[filter_col].unique()
    )

    df_filtered = df[df[filter_col].isin(filter_values)]



st.sidebar.header("📊 Visualisation")

all_columns = list(df.columns)

x_col = st.sidebar.selectbox("Choisir la variable X", all_columns)

y_options = ["Aucune"] + all_columns
y_col = st.sidebar.selectbox("Choisir la variable Y", y_options)

recommended_chart = recommend_chart(
    x_col,
    y_col,
    quantitative_cols,
    qualitative_cols,
    date_cols
)

chart_type = st.sidebar.selectbox(
    "Choisir le type de graphique",
    [
        "Automatique",
        "Bar chart",
        "Histogramme",
        "Scatter plot",
        "Boxplot",
        "Line chart"
    ]
)

if chart_type == "Automatique":
    chart_type = recommended_chart



if y_col == "Aucune":
    dynamic_title = f"{chart_type} de {x_col}"
else:
    dynamic_title = f"{chart_type} : {x_col} vs {y_col}"

st.subheader(dynamic_title)



try:
    fig = None

    if chart_type == "Bar chart":
        if y_col == "Aucune":
            counts = df_filtered[x_col].value_counts().reset_index()
            counts.columns = [x_col, "Nombre"]
            fig = px.bar(
                counts,
                x=x_col,
                y="Nombre",
                title=dynamic_title
            )
        else:
            fig = px.bar(
                df_filtered,
                x=x_col,
                y=y_col,
                title=dynamic_title
            )

    elif chart_type == "Histogramme":
        fig = px.histogram(
            df_filtered,
            x=x_col,
            title=dynamic_title
        )

    elif chart_type == "Scatter plot":
        if y_col != "Aucune":
            fig = px.scatter(
                df_filtered,
                x=x_col,
                y=y_col,
                title=dynamic_title
            )
        else:
            st.warning("Pour un Scatter plot, il faut choisir une variable Y.")

    elif chart_type == "Boxplot":
        if y_col != "Aucune":
            if x_col in qualitative_cols and y_col in quantitative_cols:
                fig = px.box(
                    df_filtered,
                    x=x_col,
                    y=y_col,
                    title=dynamic_title
                )
            elif x_col in quantitative_cols and y_col in qualitative_cols:
                fig = px.box(
                    df_filtered,
                    x=y_col,
                    y=x_col,
                    title=dynamic_title
                )
            else:
                st.warning("Pour un Boxplot, il faut une variable qualitative et une variable quantitative.")
        else:
            st.warning("Pour un Boxplot, il faut choisir une variable Y.")

    elif chart_type == "Line chart":
        if y_col != "Aucune":
            fig = px.line(
                df_filtered,
                x=x_col,
                y=y_col,
                title=dynamic_title
            )
        else:
            st.warning("Pour un Line chart, il faut choisir une variable Y.")

    if fig is not None:
        st.plotly_chart(fig, use_container_width=True)

except Exception as e:
    st.error(f"Erreur lors de la création du graphique : {e}")



st.subheader("📌 Résumé du dashboard")

st.write(f"Variable X choisie : **{x_col}**")
st.write(f"Variable Y choisie : **{y_col}**")
st.write(f"Type de graphique affiché : **{chart_type}**")
st.write(f"Type recommandé automatiquement : **{recommended_chart}**")
st.write(f"Nombre de lignes après filtre : **{df_filtered.shape[0]}**")