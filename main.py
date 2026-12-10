import pandas as pd
import streamlit as st
# -----------------------------
# Tablas de tasas actualizadas
# -----------------------------
# PRÉSTAMOS MAYORES A RD$600,000 Y DESDE 650 PUNTOS EN ADELANTE
rates_data_default = {
    "Año de la Garantía": [
        "2027-2026 0Km", "2026-2023 (usado)", "2021-2022", "2019-2020", "2018",
        "2017", "2016", "2015", "2014", "2013", "2011-2012"
    ],
    "TASA FIJA A 1 AÑO PARA RD$1,000,000 O MÁS (%)": [
        10.95, 13.75, 13.75, 14.94, 14.94,
        14.94, 14.94, 19.94, 20.49, 20.49, 20.49
    ],
    "TASA FIJA HASTA DICIEMBRE 2027 (%)": [
        10.95, 13.75, 14.74, 14.94, 16.94,
        19.74, 19.94, 19.94, 20.49, 20.49, 20.49
    ],
    "TASA FIJA HASTA DICIEMBRE 2028 (%)": [
        12.70, 14.95, 15.99, 16.19, 18.69,
        21.49, 21.69, 21.69, None, None, None
    ],
    "TASA FIJA HASTA DICIEMBRE 2029 (%)": [
        14.20, 16.20, 17.24, 17.69, 20.19,
        22.99, 23.19, 23.19, None, None, None
    ],
    "Plazo Máximo (meses)": [
        60, 60, 60, 60, 60,
        60, 60, 60, 60, 48, 42
    ],
    "Porc. Ref. Tasación (%)": [
        85, 75, 75, 75, 75,
        75, 75, 75, 75, 70, 70
    ]
}
# PRÉSTAMOS DE $1 HASTA $600,000 O MENOR DE 650 PUNTOS
rates_data_high_risk = {
    "Año de la Garantía": [
        "2027-2026 0Km", "2026-2023 (usado)", "2021-2022", "2019-2020", "2018",
        "2017", "2016", "2015", "2014", "2013", "2011-2012"
    ],
    "TASA FIJA HASTA DICIEMBRE 2027 (%)": [
        13.75, 14.75, 15.74, 15.94, 18.44,
        21.24, 21.44, 21.44, 21.99, 21.99, 21.99
    ],
    "TASA FIJA HASTA DICIEMBRE 2028 (%)": [
        15.00, 15.75, 16.74, 16.94, 19.44,
        22.24, 22.44, 22.44, None, None, None
    ],
    "TASA FIJA HASTA DICIEMBRE 2029 (%)": [
        16.25, 17.25, 18.24, 18.44, 21.69,
        24.49, 24.69, 24.69, None, None, None
    ],
    "Plazo Máximo (meses)": [
        60, 60, 60, 60, 60,
        60, 60, 60, 60, 48, 42
    ],
    "Porc. Ref. Tasación (%)": [
        85, 75, 75, 75, 75,
        75, 75, 75, 75, 70, 70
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
    st.markdown("**Revisión:** 09/12/2026")
    st.caption("La tasa puede variar para clientes de mayor riesgo.")
    # Selección tipo de cliente
    tipo = st.radio(
        "Tipo de cliente:",
        (
            "Préstamos > RD$600,000 y puntaje ≥ 650",
            "Préstamos RD$1–$600,000 o puntaje < 650",
        )
    )
    es_tipo_estandar = tipo.startswith("Préstamos >")
    data = create_dataframe(rates_data_default if es_tipo_estandar else rates_data_high_risk)
    # Selección año de garantía
    año = st.selectbox("Año de la garantía:", data["Año de la Garantía"].unique())
    if año:
        fila = data[data["Año de la Garantía"] == año].iloc[0]
        plazo_max = int(fila["Plazo Máximo (meses)"])
        st.markdown(f"**Plazo máximo:** {plazo_max} meses")
        st.markdown(f"**Porcentaje de referencia de tasación:** {fila['Porc. Ref. Tasación (%)']}%")
        # Entradas de usuario
        monto = st.number_input("Monto del préstamo (DOP):", min_value=0.0, step=1000.0)
        # Cada opción indica la columna de tasa y los meses del plazo fijo.
        plazos = {
            "Hasta diciembre 2027": ("TASA FIJA HASTA DICIEMBRE 2027 (%)", 12),
            "Hasta diciembre 2028": ("TASA FIJA HASTA DICIEMBRE 2028 (%)", 24),
            "Hasta diciembre 2029": ("TASA FIJA HASTA DICIEMBRE 2029 (%)", 36),
        }
        if es_tipo_estandar and monto >= 1_000_000:
            plazos = {
                "Fija a 1 año (monto ≥ RD$1,000,000)": (
                    "TASA FIJA A 1 AÑO PARA RD$1,000,000 O MÁS (%)", 12
                )
            }
        # Sólo mostrar plazos que tengan tasa disponible (no N/A)
        opciones_plazo = [
            etiqueta for etiqueta, (col, _) in plazos.items()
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
            columna_tasa, plazo_simbolico = plazos[plazo_op]
            tasa_base = fila[columna_tasa]
            # Ajuste máximo +1.5% si marca alguna de las dos opciones
            notas = []
            if sin_lic:
                notas.append("cliente sin licencia (seguro de deuda)")
            if salv:
                notas.append("vehículo de salvamento")
            ajuste = 1.5 if notas else 0.0
            tasa_final = tasa_base + ajuste
            cuota = calcular_cuota_con_gracia(
                monto,
                tasa_final,
                plazo_simbolico,
                e,
                gracia
            )
            st.subheader("Resultado")
            st.markdown(f"### Cuota mensual estimada: **{cuota:,.2f} DOP**")
    # Notas al pie
    st.markdown("---")
    st.markdown("**Notas:**")
    st.markdown("1. Gastos de cierre no incluidos.")
    st.markdown("2. La tasa no varía durante el plazo indicado; luego puede ajustarse a las condiciones del mercado.")
    st.markdown("*Clientes sin licencia que ameriten seguro de deuda: incrementar 1.5% a la tasa correspondiente.*")
    st.markdown("*Vehículos salvamento: incrementar 1.5% a la tasa correspondiente.*")
if __name__ == "__main__":
    main()
