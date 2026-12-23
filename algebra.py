import random
import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Práctica de Álgebra",
    page_icon="🧮",
    layout="wide",
)

# ---------------------------------------------------------
# BARRA LATERAL: CALCULADORA Y BLOC DE PROCEDIMIENTO
# ---------------------------------------------------------
with st.sidebar:
    st.header("🧮 Calculadora")
    st.write("Úsala para comprobar tus operaciones mientras resuelves.")

    # Estado para guardar el historial de la calculadora
    if "calc_history" not in st.session_state:
        st.session_state.calc_history = []

    expresion = st.text_input(
        "Operación (ej. (15 - 3) / 4):",
        placeholder="Escribe aquí tu cálculo...",
        key="calc_input",
    )

    col_calc1, col_calc2 = st.columns(2)
    with col_calc1:
        calcular = st.button("Calcular", use_container_width=True)
    with col_calc2:
        limpiar = st.button("Limpiar historial", use_container_width=True)

    if calcular and expresion:
        try:
            # Permitimos solo caracteres seguros para operaciones matemáticas básicas
            caracteres_permitidos = "0123456789+-*/(). "
            if all(c in caracteres_permitidos for c in expresion):
                resultado = eval(expresion)
                # Mostrar como entero si no tiene decimales
                if isinstance(resultado, float) and resultado.is_integer():
                    resultado = int(resultado)
                else:
                    resultado = round(resultado, 4)

                st.success(f"Resultado: **{resultado}**")
                st.session_state.calc_history.insert(0, f"{expresion} = {resultado}")
            else:
                st.error("Usa solo números y operadores (+, -, *, /, paréntesis).")
        except Exception:
            st.error("Error en la operación. Revisa la sintaxis.")

    if limpiar:
        st.session_state.calc_history = []

    # Mostrar historial reciente
    if st.session_state.calc_history:
        st.markdown("**Historial:**")
        for item in st.session_state.calc_history[:5]:
            st.caption(f"• `{item}`")

    st.divider()
    st.subheader("📝 Tu procedimiento")
    st.text_area(
        "Anota aquí tus pasos antes de ver la solución:",
        height=180,
        placeholder="Ejemplo:\n3x + 5 = 20\n3x = 20 - 5\n3x = 15\nx = 15 / 3\nx = 5",
    )


# ---------------------------------------------------------
# FUNCIÓN GENERADORA DE EJERCICIOS
# ---------------------------------------------------------
def generar_ejercicio(dificultad):
    # Elegimos primero la solución x (número entero distinto de 0) para que sea exacta
    x_sol = random.choice([i for i in range(-10, 11) if i != 0])

    if dificultad == "Básico (ax + b = c)":
        a = random.choice([i for i in range(2, 10)])
        b = random.randint(-15, 15)
        c = a * x_sol + b

        signo_b = "+" if b >= 0 else "-"
        ecuacion = f"{a}x {signo_b} {abs(b)} = {c}"

        op_inversa = "-" if b >= 0 else "+"
        paso1_val = c - b

        pasos = [
            f"1. **Ecuación original:** $${ecuacion}$$",
            f"2. **Pasamos el término independiente ({b}) al otro lado** con signo contrario:\n   $${a}x = {c} {op_inversa} {abs(b)}$$",
            f"3. **Simplificamos la resta/suma:**\n   $${a}x = {paso1_val}$$",
            f"4. **Despejamos la $x$** dividiendo ambos lados entre {a}:\n   $$x = \\frac{{{paso1_val}}}{{{a}}}$$",
            f"5. **Resultado final:**\n   $$x = {x_sol}$$",
        ]

    else:  # Intermedio (ax + b = cx + d)
        a = random.randint(2, 10)
        c = random.randint(1, 9)
        while a == c:  # Evitar que se cancelen las x
            c = random.randint(1, 9)
        b = random.randint(-12, 12)
        d = (a - c) * x_sol + b

        signo_b = "+" if b >= 0 else "-"
        signo_d = "+" if d >= 0 else "-"
        ecuacion = f"{a}x {signo_b} {abs(b)} = {c}x {signo_d} {abs(d)}"

        op_b = "-" if b >= 0 else "+"
        coef_x = a - c
        term_indep = d - b

        pasos = [
            f"1. **Ecuación original:** $${ecuacion}$$",
            f"2. **Agrupamos las $x$ a la izquierda y los números a la derecha** (cambiando de signo al pasar de lado):\n   $${a}x - {c}x = {d} {op_b} {abs(b)}$$",
            f"3. **Reducimos términos semejantes:**\n   $${coef_x}x = {term_indep}$$",
            f"4. **Despejamos la $x$** dividiendo entre {coef_x}:\n   $$x = \\frac{{{term_indep}}}{{{coef_x}}}$$",
            f"5. **Resultado final:**\n   $$x = {x_sol}$$",
        ]

    return {
        "ecuacion": ecuacion,
        "solucion": x_sol,
        "pasos": pasos,
    }


# ---------------------------------------------------------
# ÁREA PRINCIPAL: EJERCICIOS Y SOLUCIÓN PASO A PASO
# ---------------------------------------------------------
st.title("📐 Ejercicios de Álgebra de Primer Grado")
st.write("Genera una ecuación, resuélvela usando la calculadora y el bloc de la izquierda, y comprueba tu resultado.")

dificultad = st.radio(
    "Selecciona el nivel de dificultad:",
    ["Básico (ax + b = c)", "Intermedio (ax + b = cx + d)"],
    horizontal=True,
)

# Generar primer ejercicio automáticamente o al presionar el botón
if "ejercicio_actual" not in st.session_state or st.button("🔄 Generar nuevo ejercicio"):
    st.session_state.ejercicio_actual = generar_ejercicio(dificultad)
    st.session_state.mostrar_solucion = False
    st.session_state.mensaje_verificacion = None

ejercicio = st.session_state.ejercicio_actual

st.markdown("### Resuelve la siguiente ecuación:")
st.info(f"## $${ejercicio['ecuacion']}$$")

# Comprobación de respuesta del usuario
col1, col2 = st.columns([2, 1])
with col1:
    respuesta_usuario = st.number_input(
        "¿Cuál es el valor de x?",
        step=1,
        value=0,
        key="input_respuesta",
    )
with col2:
    st.write("")  # Espaciador vertical
    st.write("")
    if st.button("✅ Comprobar respuesta", use_container_width=True):
        if respuesta_usuario == ejercicio["solucion"]:
            st.success("¡Correcto! Excelente trabajo. 🎉")
        else:
            st.warning("Incorrecto. Revisa tu procedimiento o mira los pasos abajo.")

st.divider()

# Mostrar solución paso a paso
if st.button("👀 Mostrar / Ocultar solución paso a paso"):
    st.session_state.mostrar_solucion = not st.session_state.get("mostrar_solucion", False)

if st.session_state.get("mostrar_solucion", False):
    st.subheader("Solución paso a paso:")
    for paso in ejercicio["pasos"]:
        st.markdown(paso)
