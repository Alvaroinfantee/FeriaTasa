import pandas as pd
import streamlit as st

# Datos para préstamos mayores a $400,000 y puntaje ≥ 600
rates_data_default = {
    "Año de la Garantía": [
        "2025-2026", "2023-2024", "2020-2022", "2019", "2018", 
        "2017", "2016", "2015", "2014", "2013", "2010-2012", "2004-2009"
    ],
    "TASA FIJA HASTA ENERO 2026 (%)": [13.95, 15.74, 15.94, 16.49, 16.94, 17.25, 17.50, 18.49, 21.74, 21.74, 22.24, 24.24],
    "TASA FIJA HASTA JULIO 2026 (%)": [18.24, 18.24, 18.44, 18.74, 18.99, 19.24, 19.24, 20.49, 22.74, 22.74, 23.24, 25.24],
    "TASA FIJA HASTA DICIEMBRE 2027 (%)": [21.49, 21.49, 22.74, 22.74, 22.99, 23.24, 23.24, 24.49, 26.74, 26.74, 27.24, 29.24],
    "Plazo Máximo (meses)":           [60,     60,     60,     60,     60,     60,     60,     60,     60,     48,      42,      42   ],
    "Porc. Ref. Tasación (%)":       [85,     75,     75,     75,     75,     75,     75,     75,     75,     70,      70,      65   ]
}

# Datos para préstamos de $1 a $400,000 o puntaje < 600
rates_data_high_risk = {
    "Año de la Garantía": [
        "2025-2026", "2023-2024", "2020-2022", "2019", "2018", 
        "2017", "2016", "2015", "2014", "2013", "2010-2012", "2004-2009"
    ],
    "TASA FIJA HASTA ENERO 2026 (%)": [13.95, 17.24, 17.44, 17.99, 18.44, 18.75, 19.00, 19.99, 23.24, 23.24, 23.74, 25.74],
    "TASA FIJA HASTA JULIO 2026 (%)": [18.24, 18.24, 18.44, 18.74, 18.99, 19.24, 19.24, 20.49, 22.74, 22.74, 23.24, 25.24],
    "TASA FIJA HASTA DICIEMBRE 2027 (%)": [21.49, 21.49, 22.74, 22.74, 22.99, 23.24, 23.24, 24.49, 26.74, 26.74, 27.24, 29.24],
    "Plazo Máximo (meses)":            [60,     60,     60,     60,     60,     60,     60,     60,     60,     48,      42,      42   ],
    "Porc. Ref. Tasación (%)":        [85,     75,     75,     75,     75,     75,     75,     75,     75,     70,      70,      65   ]
}

def create_dataframe(data):
    return pd.DataFrame(data)

def calcular_cuota_con_gracia(monto, tasa_anual, plazo, e, gracia):
    tasa_mensual = tasa_anual / 100 / 12
    # cuota nivelada
    cuota = monto * (tasa_mensual * (1 + tasa_mensual) ** e) / ((1 + tasa_mensual) ** e - 1)
    # interés durante gracia
    monto_gracia = monto * tasa_mensual / e if gracia > 0 else 0
    return cuota + monto_gracia * gracia

def main():
    st.set_page_config(page_title="Calculadora de Tasa de Interés", layout="centered")
    st.title("Calculadora de Cuotas de Préstamo")
    st.markdown("**Revisión:** 24/07/2025")

    # Selección tipo de cliente
    tipo = st.radio(
        "Tipo de cliente:",
        ("Préstamos > $400,000 y puntaje ≥ 600", "Préstamos $1–$400,000 o puntaje < 600")
    )
    data = (create_dataframe(rates_data_default)
            if tipo.startswith("Préstamos >")
            else create_dataframe(rates_data_high_risk))

    # Selección año de garantía
    año = st.selectbox("Año de la garantía:", data["Año de la Garantía"].unique())

    if año:
        fila = data[data["Año de la Garantía"] == año].iloc[0]
        plazo_max = int(fila["Plazo Máximo (meses)"])

        # Entradas de usuario
        monto = st.number_input("Monto del préstamo (DOP):", min_value=0.0, step=1000.0)
        plazo_op = st.selectbox("Plazo fijo:", ["Hasta enero 2026", "Hasta julio 2026", "Hasta diciembre 2027"])
        e = st.number_input(f"Duración real en meses (máx. {plazo_max}):", min_value=1, max_value=plazo_max, step=1)
        gracia = st.selectbox("Meses de periodo de gracia:", [0, 1, 2])
        sin_lic = st.checkbox("Cliente sin licencia (seguro de deuda)")
        salv = st.checkbox("Vehículo de salvamento")

        if st.button("Calcular"):
            # Mapear plazo a columna y meses
            col_map = {
                "Hasta enero 2026": "TASA FIJA HASTA ENERO 2026 (%)",
                "Hasta julio 2026": "TASA FIJA HASTA JULIO 2026 (%)",
                "Hasta diciembre 2027": "TASA FIJA HASTA DICIEMBRE 2027 (%)"
            }
            tasa_base = fila[col_map[plazo_op]]
            ajuste = 0
            notas = []
            if sin_lic:
                ajuste += 1.5
                notas.append("+1.5% seguro de deuda")
            if salv:
                ajuste += 1.5
                notas.append("+1.5% vehículo salvamento")

            tasa_final = tasa_base + ajuste
            cuota = calcular_cuota_con_gracia(monto, tasa_final, plazo_map := {"Hasta enero 2026":6, 
                                                                               "Hasta julio 2026":7, 
                                                                               "Hasta diciembre 2027":12}[plazo_op],
                                              e, gracia)

            st.subheader("Resultado")
            st.markdown(f"**Tasa base:** {tasa_base:.2f}%")
            if notas:
                st.markdown(f"**Ajustes:** {' | '.join(notas)}")
            st.markdown(f"**Tasa final:** {tasa_final:.2f}%")
            st.markdown(f"**Cuota mensual estimada con gracia:** {cuota:,.2f} DOP")
            st.markdown(f"**Plazo máximo:** {plazo_max} meses")
            st.markdown(f"**Porcentaje de referencia de tasación:** {fila['Porc. Ref. Tasación (%)']}%")

    # Notas al pie
    st.markdown("---")
    st.markdown("**Notas:**")
    st.markdown("1. Gastos de cierre no incluidos")
    st.markdown("2. La tasa no varía durante el plazo indicado; luego puede ajustarse.")
    st.markdown("*Clientes sin licencia que ameriten seguro de deuda: +1.5%*")
    st.markdown("*Vehículos salvamento: +1.5%*")

if __name__ == "__main__":
    main()
