import pandas as pd
import streamlit as st

# -----------------------------
# Tablas de tasas actualizadas
# -----------------------------

# PRÉSTAMOS MAYORES A RD$600,000 Y DESDE 650 PUNTOS EN ADELANTE
rates_data_default = {
    "Año de la Garantía": [
        "2025-2026", "2023-2024", "2021-2022", "2019-2020", "2018",
        "2017", "2016", "2015", "2014", "2013", "2010-2012", "2004-2009"
    ],
    "TASA FIJA HASTA JUNIO 2026 (%)": [
        13.95, 14.95, 14.95, 15.25, 16.94,
        19.75, 19.95, 19.95, 20.50, 20.50, 20.50, 20.50
    ],
    "TASA FIJA HASTA DICIEMBRE 2026 (%)": [
        15.70, 16.70, 16.70, 17.00, 18.69,
        21.50, 21.70, 21.70, None, None, None, None
    ],
    "TASA FIJA HASTA DICIEMBRE 2027 (%)": [
        17.20, 18.20, 18.20, 18.50, 20.19,
        23.00, 23.20, 23.20, None, None, None, None
    ],
    "Plazo Máximo (meses)": [
        60, 60, 60, 60, 60,
        60, 60, 60, 60, 48, 42, 42
    ],
    "Porc. Ref. Tasación (%)": [
        85, 75, 75, 75, 75,
        75, 75, 75, 75, 70, 70, 65
    ]
}

# PRÉSTAMOS DE $1 HASTA $600,000 O MENOR DE 650 PUNTOS
rates_data_high_risk = {
    "Año de la Garantía": [
        "2025-2026", "2023-2024", "2021-2022", "2019-2020", "2018",
        "2017", "2016", "2015", "2014", "2013", "2010-2012", "2004-2009"
    ],
    "TASA FIJA HASTA JUNIO 2026 (%)": [
        13.95, 15.95, 15.95, 16.25, 18.44,
        21.25, 21.45, 21.45, 22.00, 22.00, 22.00, 22.00
    ],
    "TASA FIJA HASTA DICIEMBRE 2026 (%)": [
        15.70, 17.45, 17.45, 17.75, 19.44,
        22.25, 22.45, 22.45, None, None, None, None
    ],
    "TASA FIJA HASTA DICIEMBRE 2027 (%)": [
        17.20, 19.70, 19.70, 20.00, 21.69,
        24.50, 24.70, 24.70, None, None, None, None
    ],
    "Plazo Máximo (meses)": [
        60, 60, 60, 60, 60,
        60, 60, 60, 60, 48, 42, 42
    ],
    "Porc. Ref. Tasación (%)": [
        85, 75, 75, 75, 75,
        75, 75, 75, 75, 70, 70, 65
    ]
}


def create_dataframe(data):
    return pd.DataFrame(data)


def calcular_cuota_con_gracia(monto, tasa_anual, plazo, e, gracia):
    """
    plazo se deja en la firma por compatibilidad, pero no se usa en el cálculo.
    e = número de meses reales del préstamo
    gracia = meses de gracia (0, 1, 2)
    """
    tasa_mensual = tasa_anual / 100 / 12
    # cuota nivelada normal
    cuota = monto * (tasa_mensual * (1 + tasa_mensual) ** e) / ((1 + tasa_mensual) ** e - 1)
    # interés durante la gracia (simple, sobre saldo inicial)
    monto_gracia = monto * tasa_mensual / e if gracia > 0 else 0
    return cuota + monto_gracia * gracia


def main():
    st.set_page_config(page_title="Calculadora de Tasa de Interés", layout="centered")
    st.title("Calculadora de Cuotas de Préstamo")
    st.markdown("**Revisión:** 09/12/2025")
    st.caption("La tasa puede variar para clientes de mayor riesgo.")

    # Selección tipo de cliente
    tipo = st.radio(
        "Tipo de cliente:",
        (
            "Préstamos > RD$600,000 y puntaje ≥ 650",
            "Préstamos RD$1–$600,000 o puntaje < 650",
        )
    )

    data = (
        create_dataframe(rates_data_default)
        if tipo.startswith("Préstamos >")
        else create_dataframe(rates_data_high_risk)
    )

    # Selección año de garantía
    año = st.selectbox("Año de la garantía:", data["Año de la Garantía"].unique())

    if año:
        fila = data[data["Año de la Garantía"] == año].iloc[0]
        plazo_max = int(fila["Plazo Máximo (meses)"])

        st.markdown(f"**Plazo máximo:** {plazo_max} meses")
        st.markdown(f"**Porcentaje de referencia de tasación:** {fila['Porc. Ref. Tasación (%)']}%")

        # Entradas de usuario
        monto = st.number_input("Monto del préstamo (DOP):", min_value=0.0, step=1000.0)

        # Mapear columnas de tasas a etiquetas de plazos
        col_map = {
            "Hasta junio 2026": "TASA FIJA HASTA JUNIO 2026 (%)",
            "Hasta diciembre 2026": "TASA FIJA HASTA DICIEMBRE 2026 (%)",
            "Hasta diciembre 2027": "TASA FIJA HASTA DICIEMBRE 2027 (%)",
        }

        # Sólo mostrar plazos que tengan tasa disponible (no N/A)
        opciones_plazo = [
            etiqueta for etiqueta, col in col_map.items()
            if not pd.isna(fila[col])
        ]

        plazo_op = st.selectbox("Plazo fijo disponible:", opciones_plazo)

        e = st.number_input(
            f"Duración real en meses (máx. {plazo_max}):",
            min_value=1,
            max_value=plazo_max,
            step=1,
        )
        gracia = st.selectbox("Meses de periodo de gracia:", [0, 1, 2])
        sin_lic = st.checkbox("Cliente sin licencia (seguro de deuda)")
        salv = st.checkbox("Vehículo de salvamento")

        if st.button("Calcular"):
            # Tasa base según el plazo elegido
            tasa_base = fila[col_map[plazo_op]]

            # -------------------------
            # NUEVA LÓGICA DE AJUSTE
            # Máximo +1.5% aunque marque una o ambas
            # -------------------------
            notas = []
            if sin_lic:
                notas.append("cliente sin licencia (seguro de deuda)")
            if salv:
                notas.append("vehículo de salvamento")

            ajuste = 1.5 if notas else 0.0
            tasa_final = tasa_base + ajuste

            # Mapeo simbólico (no afecta el cálculo, se mantiene el parámetro por compatibilidad)
            plazo_simbolico = {
                "Hasta junio 2026": 6,
                "Hasta diciembre 2026": 12,
                "Hasta diciembre 2027": 24,
            }[plazo_op]

            cuota = calcular_cuota_con_gracia(
                monto,
                tasa_final,
                plazo_simbolico,
                e,
                gracia
            )

            st.subheader("Resultado")
            st.markdown(f"**Tasa base:** {tasa_base:.2f}%")
            if notas:
                st.markdown(f"**Ajustes:** +1.5% ({' | '.join(notas)})")
            st.markdown(f"**Tasa final:** {tasa_final:.2f}%")
            st.markdown(f"**Cuota mensual estimada con gracia:** {cuota:,.2f} DOP")

    # Notas al pie
    st.markdown("---")
    st.markdown("**Notas:**")
    st.markdown("1. Gastos de cierre no incluidos.")
    st.markdown("2. La tasa no varía durante el plazo indicado; luego puede ajustarse a las condiciones del mercado.")
    st.markdown("*Clientes sin licencia que ameriten seguro de deuda: incrementar 1.5% a la tasa correspondiente.*")
    st.markdown("*Vehículos salvamento: incrementar 1.5% a la tasa correspondiente.*")


if __name__ == "__main__":
    main()
