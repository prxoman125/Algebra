import random
import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Práctica de Álgebra - Nivel Intermedio",
    page_icon="🧮",
    layout="wide",
)

# ---------------------------------------------------------
# CSS PARA LA CALCULADORA FLOTANTE
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    /* Hacemos que el contenedor de la calculadora flote a la izquierda */
    [data-testid="stSidebar"] {
        background-color: transparent;
    }
    div[data-testid="stSidebarUserContent"] {
        position: fixed;
        top: 20px;
        left: 20px;
        width: 300px;
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        z-index: 9999;
        border: 1px solid #d1d5db;
    }
    /* Ajuste para modo oscuro si el usuario lo tiene activo */
    @media (prefers-color-scheme: dark) {
        div[data-testid="stSidebarUserContent"] {
            background-color: #262730;
            border: 1px solid #4e505e;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# CALCULADORA FLOTANTE (EN EL PANEL IZQUIERDO)
# ---------------------------------------------------------
with st.sidebar:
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

# Inicializar ejercicio y estados
if "ejercicio_actual" not in st.session_state:
    st.session_state.ejercicio_actual = generar_ejercicio_intermedio()
if "intento_valido" not in st.session_state:
    st.session_state.intento_valido = False

if st.button("🔄 Generar nuevo ejercicio"):
    st.session_state.ejercicio_actual = generar_ejercicio_intermedio()
    st.session_state.procedimiento_usuario = ""
    st.session_state.intento_valido = False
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
    # Verificamos que el bloc de notas no esté vacío (al menos 15 caracteres para evitar solo un espacio o una letra)
    if len(procedimiento.strip()) < 15:
        st.error("⚠️ **Debes escribir tu procedimiento** en el cuadro de texto antes de comprobar el resultado.")
    else:
        if respuesta_usuario == ejercicio["solucion"]:
            st.success("¡Correcto! Excelente trabajo con tu procedimiento. 🎉")
            st.balloons()
        else:
            st.warning("Incorrecto. Revisa los signos o las operaciones en tu procedimiento e inténtalo de nuevo.")
