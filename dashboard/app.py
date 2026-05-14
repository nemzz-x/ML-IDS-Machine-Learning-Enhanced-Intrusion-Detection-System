# app.py
import streamlit as st
import pandas as pd
import joblib
import numpy as np

@st.cache_resource
def load_model():
    return joblib.load('models/rf_model.joblib')

model = load_model()
st.title("🔐 Système de Détection d'Intrusion (ML)")
st.subheader("Téléversez des données de trafic réseau (CSV) pour détecter les attaques.")

st.divider()

uploaded_file = st.file_uploader("📁 Téléverser un fichier CSV prétraité", type=['csv'])

if uploaded_file is not None:
    try:
        data = pd.read_csv(uploaded_file)
        st.success(f"✅ Fichier chargé avec succès : {data.shape[0]} lignes, {data.shape[1]} colonnes.")

        data.replace([np.inf, -np.inf], np.nan, inplace=True)
        data.dropna(inplace=True)

        # === PREPROCESSING FIX ===
        # Create a copy for prediction so we don't alter the original dataframe displayed later
        X_predict = data.copy()

        # 1. Automatically remove target column before prediction
        if 'Attack_Binary' in X_predict.columns:
            X_predict = X_predict.drop(columns=['Attack_Binary'])

        # Scikit-learn saves the expected features from training in `feature_names_in_`
        if hasattr(model, 'feature_names_in_'):
            expected_features = model.feature_names_in_
            
            # 2. Align columns / 3. Add missing (with 0) / 4. Reorder / 5. Ignore extra
            # pandas.reindex automatically does all of this in one efficient step
            X_predict = X_predict.reindex(columns=expected_features, fill_value=0)

        # Pass the preprocessed data to the model
        predictions = model.predict(X_predict)
        label_map = {0: 'Trafic normal', 1: 'Attaque détectée'}
        readable_preds = [label_map.get(p, 'Inconnu') for p in predictions]

        data['Prédiction'] = readable_preds
        st.divider()
        st.subheader("📊 Résultats de prédiction :")
        st.dataframe(data.head(10), use_container_width=True)

        summary = data['Prédiction'].value_counts()
        st.subheader("📈 Résumé statistique :")
        st.bar_chart(summary)

    except Exception as e:
        st.error(f"❌ Échec du traitement du fichier : {e}")
else:
    st.info("📌 Veuillez téléverser un fichier CSV pour commencer.")
