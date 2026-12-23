import random
import streamlit as st

# Configuración de la página (sin barra lateral inicial)
st.set_page_config(
    page_title="Práctica de Álgebra - Nivel Intermedio",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------
# CSS: MODO OSCURO Y CALCULADORA FLOTANTE FIJA A LA IZQUIERDA
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    /* Ocultar completamente cualquier rastro de la barra lateral deslizable */
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }

    /* Desplazar el contenido principal a la derecha para dejar espacio a la calculadora */
    .main .block-container {
        margin-left: 340px !important;
        max-width: calc(100% - 370px) !important;
        padding-top: 2rem;
    }

    /* Contenedor flotante fijo a la izquierda */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.calc-marker) {
        position: fixed !important;
        top: 24px !important;
        left: 24px !important;
        width: 290px !important;
        z-index: 9999 !important;
        background-color: var(--secondary-background-color, #1e1f26) !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 14px !important;
        padding: 16px !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45) !important;
        color: var(--text-color, #fafafa) !important;
    }

    /* Ajustes de contraste para modo oscuro en campos de texto */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.calc-marker) input {
        background-color: var(--background-color, #0e1117) !important;
        color: var(--text-color, #fafafa) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
    }

    /* Ajuste en pantallas pequeñas para que no se encime */
    @media (max-width: 900px) {
        .main .block-container {
            margin-left: 0 !important;
            max-width: 100% !important;
        }
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.calc-marker) {
            position: relative !important;
            top: 0 !important;
            left: 0 !important;
            width: 100% !important;
            margin-bottom: 1.5rem !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# CALCULADORA FLOTANTE (SIN SIDEBAR)
# ---------------------------------------------------------
with st.container(border=True):
    st.markdown('<span class="calc-marker"></span>', unsafe_allow_html=True)
    st.markdown("### 🧮 Calculadora")

    if "calc_history" not in st.session_state:
        st.session_state.calc_history = []

    expresion = st.text_input(
        "Operación:",
        placeholder="Ej: (15 - 3) / 4",
        key="calc_input",
    )

    col_calc1, col_calc2 = st.columns(2)
    with col_calc1:
        calcular = st.button("Calcular", use_container_width=True)
    with col_calc2:
        limpiar = st.button("Limpiar", use_container_width=True)

    if calcular and expresion:
        try:
            caracteres_permitidos = "0123456789+-*/(). "
            if all(c in caracteres_permitidos for c in expresion):
                resultado = eval(expresion)
                if isinstance(resultado, float) and resultado.is_integer():
                    resultado = int(resultado)
                else:
                    resultado = round(resultado, 4)

                st.success(f"= **{resultado}**")
                st.session_state.calc_history.insert(0, f"{expresion} = {resultado}")
            else:
                st.error("Solo números y +, -, *, /, ( ).")
        except Exception:
            st.error("Error de sintaxis.")

    if limpiar:
        st.session_state.calc_history = []

    if st.session_state.calc_history:
        st.caption("**Historial:**")
        for item in st.session_state.calc_history[:3]:
            st.caption(f"• `{item}`")


# ---------------------------------------------------------
# FUNCIÓN GENERADORA (SOLO NIVEL INTERMEDIO)
# ---------------------------------------------------------
def generar_ejercicio_intermedio():
    x_sol = random.choice([i for i in range(-10, 11) if i != 0])
    a = random.randint(2, 10)
    c = random.randint(1, 9)
    while a == c:
        c = random.randint(1, 9)
    b = random.randint(-12, 12)
    d = (a - c) * x_sol + b

    signo_b = "+" if b >= 0 else "-"
    signo_d = "+" if d >= 0 else "-"
    ecuacion = f"{a}x {signo_b} {abs(b)} = {c}x {signo_d} {abs(d)}"

    return {
        "ecuacion": ecuacion,
        "solucion": x_sol,
    }


# ---------------------------------------------------------
# ÁREA PRINCIPAL
# ---------------------------------------------------------
st.title("📐 Práctica de Álgebra (Nivel Intermedio)")
st.write("Para validar tu respuesta es **obligatorio** escribir tu procedimiento completo.")

if "ejercicio_actual" not in st.session_state:
    st.session_state.ejercicio_actual = generar_ejercicio_intermedio()

if st.button("🔄 Generar nuevo ejercicio"):
    st.session_state.ejercicio_actual = generar_ejercicio_intermedio()
    st.session_state.procedimiento_usuario = ""
    st.rerun()

ejercicio = st.session_state.ejercicio_actual

st.markdown("### Resuelve la siguiente ecuación:")
st.info(f"## $${ejercicio['ecuacion']}$$")

# ---------------------------------------------------------
# PROCEDIMIENTO OBLIGATORIO Y RESPUESTA
# ---------------------------------------------------------
st.markdown("### 1. Desarrolla tu procedimiento (Obligatorio)")
procedimiento = st.text_area(
    "Escribe aquí los pasos que seguiste para despejar la x:",
    height=180,
    key="procedimiento_usuario",
    placeholder="Ejemplo:\n5x - 2x = 10 + 4\n3x = 14...",
)

st.markdown("### 2. Ingresa tu resultado")
col1, col2 = st.columns([2, 1])
with col1:
    respuesta_usuario = st.number_input(
        "¿Cuál es el valor de x?",
        step=1,
        value=0,
        key="input_respuesta",
    )
with col2:
    st.write("")
    st.write("")
    comprobar = st.button("✅ Comprobar respuesta", use_container_width=True)

if comprobar:
    if len(procedimiento.strip()) < 15:
        st.error("⚠️ **Debes escribir tu procedimiento** en el cuadro de texto antes de comprobar el resultado.")
    else:
        if respuesta_usuario == ejercicio["solucion"]:
            st.success("¡Correcto! Excelente trabajo con tu procedimiento. 🎉")
            st.balloons()
        else:
            st.warning("Incorrecto. Revisa los signos o las operaciones en tu procedimiento e inténtalo de nuevo.")
