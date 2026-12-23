import streamlit as st
import numpy as np
import plotly.graph_objects as go
from google import genai
from google.genai import types

# ==========================================
# CONFIGURACIÓN DE LA PÁGINA
# ==========================================
st.set_page_config(
    page_title="Álgebra Lineal Visual | Tutor IA",
    page_icon="📐",
    layout="wide"
)

# ==========================================
# INICIALIZACIÓN DE SESSION STATE
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "¡Hola! Soy tu tutor de Álgebra Lineal. Estoy aquí para ayudarte a *ver* las matemáticas, no solo a memorizar fórmulas. Mueve los controles en el laboratorio y, si tienes alguna duda o te atascas en un reto, escríbeme."
        }
    ]

if "challenges" not in st.session_state:
    st.session_state.challenges = {}

if "progress" not in st.session_state:
    st.session_state.progress = {
        "Módulo 1: Vectores": False,
        "Módulo 2: Combinaciones y Span": False,
        "Módulo 3: Matrices y Transformaciones": False,
        "Módulo 4: Determinantes y Eigenvalores": False
    }

# ==========================================
# FUNCIONES AUXILIARES DE VISUALIZACIÓN (PLOTLY)
# ==========================================
def plot_grid_and_vectors(matrix=np.eye(2), vectors=None, show_area=False, title="", range_lim=6):
    """
    Crea un gráfico 2D estilo 3Blue1Brown con la cuadrícula transformada,
    vectores base i_hat, j_hat y vectores personalizados.
    """
    fig = go.Figure()

    # 1. Cuadrícula original tenue (referencia)
    grid_vals = np.arange(-10, 11, 1)
    for k in grid_vals:
        fig.add_trace(go.Scatter(
            x=[k, k], y=[-10, 10], mode='lines',
            line=dict(color='rgba(150, 150, 150, 0.15)', width=1),
            hoverinfo='skip', showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=[-10, 10], y=[k, k], mode='lines',
            line=dict(color='rgba(150, 150, 150, 0.15)', width=1),
            hoverinfo='skip', showlegend=False
        ))

    # 2. Cuadrícula transformada (si la matriz no es la identidad)
    if not np.allclose(matrix, np.eye(2)):
        for k in np.arange(-8, 9, 1):
            # Líneas verticales transformadas
            p1 = matrix @ np.array([k, -8])
            p2 = matrix @ np.array([k, 8])
            fig.add_trace(go.Scatter(
                x=[p1[0], p2[0]], y=[p1[1], p2[1]], mode='lines',
                line=dict(color='rgba(0, 180, 216, 0.35)', width=1.2),
                hoverinfo='skip', showlegend=False
            ))
            # Líneas horizontales transformadas
            p3 = matrix @ np.array([-8, k])
            p4 = matrix @ np.array([8, k])
            fig.add_trace(go.Scatter(
                x=[p3[0], p4[0]], y=[p3[1], p4[1]], mode='lines',
                line=dict(color='rgba(0, 180, 216, 0.35)', width=1.2),
                hoverinfo='skip', showlegend=False
            ))

    # 3. Área del determinante (paralelogramo formado por i_hat y j_hat transformados)
    if show_area:
        i_t = matrix @ np.array([1, 0])
        j_t = matrix @ np.array([0, 1])
        det = np.linalg.det(matrix)
        fill_color = 'rgba(46, 204, 113, 0.35)' if det >= 0 else 'rgba(231, 76, 60, 0.35)'
        fig.add_trace(go.Scatter(
            x=[0, i_t[0], i_t[0] + j_t[0], j_t[0], 0],
            y=[0, i_t[1], i_t[1] + j_t[1], j_t[1], 0],
            fill='toself', fillcolor=fill_color,
            line=dict(color='rgba(255,255,255,0.6)', width=1.5),
            name=f'Área (Det = {det:.2f})', hoverinfo='name'
        ))

    # 4. Ejes principales
    fig.add_hline(y=0, line_width=1.5, line_color="rgba(255,255,255,0.5)")
    fig.add_vline(x=0, line_width=1.5, line_color="rgba(255,255,255,0.5)")

    # 5. Dibujar vectores personalizados como flechas (annotations)
    if vectors:
        for vec in vectors:
            x0, y0 = vec.get("origin", (0, 0))
            x1, y1 = vec["coords"]
            color = vec.get("color", "#FFD166")
            label = vec.get("label", "")
            width = vec.get("width", 3)

            # Línea del vector (para que aparezca en leyenda)
            fig.add_trace(go.Scatter(
                x=[x0, x1], y=[y0, y1], mode='lines+markers',
                line=dict(color=color, width=width),
                marker=dict(size=[4, 8], color=color),
                name=label
            ))
            # Punta de flecha usando anotación
            fig.add_annotation(
                x=x1, y=y1, ax=x0, ay=y0,
                xref='x', yref='y', axref='x', ayref='y',
                showarrow=True, arrowhead=2, arrowsize=1.3, arrowwidth=width,
                arrowcolor=color
            )

    fig.update_layout(
        title=title,
        xaxis=dict(range=[-range_lim, range_lim], zeroline=False, showgrid=False),
        yaxis=dict(range=[-range_lim, range_lim], scaleanchor="x", scaleratio=1, zeroline=False, showgrid=False),
        template="plotly_dark",
        height=480,
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01, bgcolor="rgba(0,0,0,0.5)")
    )
    return fig


def ask_gemini_tutor(api_key, modulo_actual, user_prompt, chat_history):
    """Conecta con Gemini usando el método socrático."""
    if not api_key:
        return "⚠️ Por favor, ingresa tu `GEMINI_API_KEY` en la barra lateral izquierda para activar el Tutor IA."
    try:
        client = genai.Client(api_key=api_key)
        system_instruction = f"""
        Eres un Maestro Virtual de Álgebra Lineal al estilo de 3Blue1Brown (Grant Sanderson).
        El estudiante se encuentra actualmente en: {modulo_actual}.

        REGLAS PEDAGÓGICAS ESTRICTAS:
        1. Usa el MÉTODO SOCRÁTICO: NUNCA des la respuesta directa a un ejercicio ni a un cálculo que el estudiante deba hacer.
        2. Haz preguntas guía cortas y claras para que el propio estudiante descubra la respuesta.
        3. Usa analogías visuales y geométricas (flechas, estiramientos del espacio, áreas, cuadrículas que se inclinan).
        4. Sé alentador, conciso y utiliza LaTeX ($...$) cuando escribas vectores o matrices.
        """
        # Construir contexto reciente (últimos 6 mensajes para mantener eficiencia)
        conversation = []
        for msg in chat_history[-6:]:
            role = "user" if msg["role"] == "user" else "model"
            conversation.append(types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])]))
        conversation.append(types.Content(role="user", parts=[types.Part.from_text(text=user_prompt)]))

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=conversation,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.6
            )
        )
        return response.text
    except Exception as e:
        return f"❌ Error al conectar con Gemini: {str(e)}"


# ==========================================
# BARRA LATERAL (NAVEGACIÓN Y API KEY)
# ==========================================
st.sidebar.title("📐 Álgebra Lineal Visual")
api_key = st.sidebar.text_input("GEMINI_API_KEY", type="password", help="Necesaria para usar el Tutor IA en tiempo real.")

st.sidebar.divider()
st.sidebar.subheader("🗺️ Ruta de Aprendizaje")
modulo = st.sidebar.radio(
    "Selecciona un módulo:",
    list(st.session_state.progress.keys())
)

# Indicador de progreso
completados = sum(st.session_state.progress.values())
st.sidebar.progress(completados / len(st.session_state.progress))
st.sidebar.caption(f"Progreso: {completados} / {len(st.session_state.progress)} retos completados")

# ==========================================
# CONTENIDO PRINCIPAL POR MÓDULO
# ==========================================
st.title(modulo)

# ------------------------------------------
# MÓDULO 1: VECTORES
# ------------------------------------------
if modulo == "Módulo 1: Vectores":
    st.markdown("""
    ### 💡 Intuición Geométrica
    En lugar de pensar en un vector solo como una lista de números, imagínalo como una **flecha que parte del origen $(0,0)$**. 
    El primer número te dice cuántos pasos dar hacia la derecha (o izquierda si es negativo), y el segundo cuántos dar hacia arriba (o abajo).
    """)
    st.latex(r"\vec{v} = \begin{bmatrix} x \\ y \end{bmatrix}, \qquad \vec{v} + \vec{w} = \begin{bmatrix} v_x + w_x \\ v_y + w_y \end{bmatrix}, \qquad c \cdot \vec{v} = \begin{bmatrix} c \cdot v_x \\ c \cdot v_y \end{bmatrix}")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("🧪 Laboratorio Interactivo")
        vx = st.slider("Vector v (x)", -4.0, 4.0, 2.0, 0.5)
        vy = st.slider("Vector v (y)", -4.0, 4.0, 1.0, 0.5)
        c = st.slider("Escalar c (para c·v)", -2.0, 2.0, 1.0, 0.5)
        st.divider()
        wx = st.slider("Vector w (x)", -4.0, 4.0, -1.0, 0.5)
        wy = st.slider("Vector w (y)", -4.0, 4.0, 2.0, 0.5)

        v_scaled = (c * vx, c * vy)
        suma = (v_scaled[0] + wx, v_scaled[1] + wy)
        st.info(f"**Resultado:** $c\\vec{{v}} + \\vec{{w}} = [{suma[0]:.1f},\\ {suma[1]:.1f}]^T$")

    with col2:
        vectores = [
            {"coords": v_scaled, "color": "#00B4D8", "label": f"c·v = ({v_scaled[0]:.1f}, {v_scaled[1]:.1f})"},
            {"coords": (wx, wy), "color": "#FF6B6B", "label": f"w = ({wx:.1f}, {wy:.1f})"},
            {"coords": (suma[0], suma[1]), "origin": v_scaled, "color": "rgba(255,107,107,0.4)", "label": "w trasladado", "width": 2},
            {"coords": suma, "color": "#FFD166", "label": f"c·v + w = ({suma[0]:.1f}, {suma[1]:.1f})", "width": 4}
        ]
        st.plotly_chart(plot_grid_and_vectors(vectors=vectores, title="Suma (punta con cola) y Escalado"), use_container_width=True)

    # Mini-reto dinámico
    st.divider()
    st.subheader("🎯 Mini-Reto Práctico")
    if "mod1" not in st.session_state.challenges:
        st.session_state.challenges["mod1"] = {
            "v": np.random.randint(-3, 4, size=2),
            "c": int(np.random.choice([-2, 2, 3]))
        }
    ch = st.session_state.challenges["mod1"]
    ans_x, ans_y = ch["c"] * ch["v"][0], ch["c"] * ch["v"][1]

    st.write(f"Si $\\vec{{v}} = [{ch['v'][0]}, {ch['v'][1]}]^T$ y lo escalamos por $c = {ch['c']}$, ¿cuáles son las coordenadas del nuevo vector $c\\vec{{v}}$?")
    c1, c2, c3 = st.columns([1, 1, 2])
    rx = c1.number_input("Componente X:", value=0, step=1, key="m1_x")
    ry = c2.number_input("Componente Y:", value=0, step=1, key="m1_y")
    if c3.button("Comprobar respuesta", key="btn_m1"):
        if rx == ans_x and ry == ans_y:
            st.success(f"¡Correcto! Multiplicar por {ch['c']} estira (o invierte si es negativo) cada componente: $[{ans_x}, {ans_y}]^T$.")
            st.session_state.progress[modulo] = True
        else:
            st.error("Aún no es exacto. Intenta multiplicar tanto $x$ como $y$ por el escalar, o pregúntale una pista al Tutor IA.")
    if st.button("Generar nuevo reto", key="new_m1"):
        del st.session_state.challenges["mod1"]
        st.rerun()

# ------------------------------------------
# MÓDULO 2: COMBINACIONES LINEALES Y SPAN
# ------------------------------------------
elif modulo == "Módulo 2: Combinaciones y Span":
    st.markdown("""
    ### 💡 Intuición Geométrica
    Una **combinación lineal** consiste en tomar dos vectores $\\vec{v}$ y $\\vec{w}$, estirarlos o encogerlos con escalares ($a$ y $b$) y sumarlos.
    El **Espacio Generado (Span)** es el conjunto de *todos los puntos posibles* a los que puedes llegar haciendo eso.
    * Si $\\vec{v}$ y $\\vec{w}$ apuntan en direcciones distintas, su Span es **todo el plano 2D**.
    * Si son colineales (uno es múltiplo del otro), están atrapados en **una sola línea**.
    """)
    st.latex(r"\text{Span}(\vec{v}, \vec{w}) = \{ a\vec{v} + b\vec{w} \mid a, b \in \mathbb{R} \}")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("🧪 Laboratorio Interactivo")
        vx = st.slider("v (x)", -3.0, 3.0, 2.0, 1.0)
        vy = st.slider("v (y)", -3.0, 3.0, 1.0, 1.0)
        wx = st.slider("w (x)", -3.0, 3.0, 1.0, 1.0)
        wy = st.slider("w (y)", -3.0, 3.0, -1.0, 1.0)
        st.divider()
        a = st.slider("Escalar a (para v)", -2.0, 2.0, 1.0, 0.5)
        b = st.slider("Escalar b (para w)", -2.0, 2.0, 1.0, 0.5)

        det_vw = vx * wy - vy * wx
        if np.isclose(det_vw, 0):
            st.warning("⚠️ ¡Vectores linealmente dependientes! Su Span es solo una **línea** (o un punto).")
        else:
            st.success("✅ ¡Vectores linealmente independientes! Su Span cubre **todo el plano 2D**.")

    with col2:
        comb = (a * vx + b * wx, a * vy + b * wy)
        vectores = [
            {"coords": (vx, vy), "color": "#00B4D8", "label": f"v = ({vx:.0f}, {vy:.0f})"},
            {"coords": (wx, wy), "color": "#FF6B6B", "label": f"w = ({wx:.0f}, {wy:.0f})"},
            {"coords": comb, "color": "#FFD166", "label": f"a·v + b·w = ({comb[0]:.1f}, {comb[1]:.1f})", "width": 4}
        ]
        st.plotly_chart(plot_grid_and_vectors(vectors=vectores, title="Combinación lineal a·v + b·w"), use_container_width=True)

    st.divider()
    st.subheader("🎯 Mini-Reto Práctico")
    if "mod2" not in st.session_state.challenges:
        k = int(np.random.choice([2, 3, -2]))
        es_dependiente = bool(np.random.choice([True, False]))
        v = np.array([1, 2])
        w = k * v if es_dependiente else np.array([1, -1])
        st.session_state.challenges["mod2"] = {"v": v, "w": w, "dep": es_dependiente}

    ch = st.session_state.challenges["mod2"]
    st.write(f"Observa los vectores $\\vec{{v}} = [{ch['v'][0]}, {ch['v'][1]}]^T$ y $\\vec{{w}} = [{ch['w'][0]}, {ch['w'][1]}]^T$. ¿Cuál es su Span?")
    opcion = st.radio("Selecciona tu deducción:", ["Una línea recta (dependientes)", "Todo el plano 2D (independientes)"], key="m2_radio")
    if st.button("Comprobar respuesta", key="btn_m2"):
        correcta = "Una línea recta (dependientes)" if ch["dep"] else "Todo el plano 2D (independientes)"
        if opcion == correcta:
            st.success("¡Excelente intuición! Has identificado correctamente si un vector aporta una nueva dirección.")
            st.session_state.progress[modulo] = True
        else:
            st.error("Revisa si uno de los vectores es simplemente un múltiplo escalar del otro.")
    if st.button("Generar nuevo reto", key="new_m2"):
        del st.session_state.challenges["mod2"]
        st.rerun()

# ------------------------------------------
# MÓDULO 3: MATRICES COMO TRANSFORMACIONES
# ------------------------------------------
elif modulo == "Módulo 3: Matrices y Transformaciones":
    st.markdown("""
    ### 💡 Intuición Geométrica
    Una matriz $2 \\times 2$ no es solo una caja de números: **es una transformación del espacio**.
    La primera columna te dice **dónde aterriza $\\hat{i} = [1, 0]^T$** (vector verde).  
    La segunda columna te dice **dónde aterriza $\\hat{j} = [0, 1]^T$** (vector rojo).  
    El resto del plano simplemente sigue ese mismo estiramiento, rotación o cizallamiento.
    """)
    st.latex(r"A = \begin{bmatrix} \color{lightgreen}{a} & \color{salmon}{b} \\ \color{lightgreen}{c} & \color{salmon}{d} \end{bmatrix}, \quad A\hat{i} = \begin{bmatrix} a \\ c \end{bmatrix}, \quad A\hat{j} = \begin{bmatrix} b \\ d \end{bmatrix}")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("🧪 Laboratorio Interactivo")
        preset = st.selectbox("Cargar transformación clásica:", ["Personalizada", "Rotación 90°", "Cizallamiento (Shear)", "Escalado 2x"])
        if preset == "Rotación 90°":
            da, db, dc, dd = 0.0, -1.0, 1.0, 0.0
        elif preset == "Cizallamiento (Shear)":
            da, db, dc, dd = 1.0, 1.0, 0.0, 1.0
        elif preset == "Escalado 2x":
            da, db, dc, dd = 2.0, 0.0, 0.0, 2.0
        else:
            da, db, dc, dd = 1.0, 0.0, 0.0, 1.0

        a = st.slider("a (i_x)", -3.0, 3.0, da, 0.5)
        b = st.slider("b (j_x)", -3.0, 3.0, db, 0.5)
        c = st.slider("c (i_y)", -3.0, 3.0, dc, 0.5)
        d = st.slider("d (j_y)", -3.0, 3.0, dd, 0.5)
        M = np.array([[a, b], [c, d]])

    with col2:
        i_hat = M @ np.array([1, 0])
        j_hat = M @ np.array([0, 1])
        vectores = [
            {"coords": tuple(i_hat), "color": "#2ECC71", "label": f"î transformado ({i_hat[0]:.1f}, {i_hat[1]:.1f})", "width": 4},
            {"coords": tuple(j_hat), "color": "#E74C3C", "label": f"ĵ transformado ({j_hat[0]:.1f}, {j_hat[1]:.1f})", "width": 4}
        ]
        st.plotly_chart(plot_grid_and_vectors(matrix=M, vectors=vectores, title="Transformación del plano 2D", range_lim=5), use_container_width=True)

    st.divider()
    st.subheader("🎯 Mini-Reto Práctico")
    if "mod3" not in st.session_state.challenges:
        st.session_state.challenges["mod3"] = {"M": np.array([[2, 0], [0, 3]]), "v": np.array([1, 2])}
    ch = st.session_state.challenges["mod3"]
    res = ch["M"] @ ch["v"]
    st.write(f"Aplica la matriz $A = \\begin{{bmatrix}} {ch['M'][0,0]} & {ch['M'][0,1]} \\\\ {ch['M'][1,0]} & {ch['M'][1,1]} \\end{{bmatrix}}$ al vector $\\vec{{v}} = [{ch['v'][0]}, {ch['v'][1]}]^T$. ¿Dónde aterriza?")
    c1, c2, c3 = st.columns([1, 1, 2])
    rx = c1.number_input("Nueva X:", value=0, key="m3_x")
    ry = c2.number_input("Nueva Y:", value=0, key="m3_y")
    if c3.button("Comprobar respuesta", key="btn_m3"):
        if rx == res[0] and ry == res[1]:
            st.success(f"¡Exacto! $A\\vec{{v}} = [{res[0]}, {res[1]}]^T$. La matriz estiró X por 2 e Y por 3.")
            st.session_state.progress[modulo] = True
        else:
            st.error("Recuerda: el nuevo vector es $x$ veces la primera columna más $y$ veces la segunda columna.")

# ------------------------------------------
# MÓDULO 4: DETERMINANTES Y EIGENVALORES
# ------------------------------------------
elif modulo == "Módulo 4: Determinantes y Eigenvalores":
    st.markdown("""
    ### 💡 Intuición Geométrica
    * **Determinante $\\det(A)$:** Es el factor por el cual la matriz **escala el área** del cuadrado unitario inicial. Si es negativo, ¡el espacio se volteó como un espejo! Si es $0$, el espacio se aplastó en una línea o punto.
    * **Eigenvectores y Eigenvalores:** La mayoría de los vectores cambian de dirección cuando transformas el espacio. Los **eigenvectores** son los vectores especiales que **mantienen su propia línea** y solo se estiran/encogen por un factor llamado **eigenvalor ($\\lambda$)**.
    """)
    st.latex(r"\det\begin{bmatrix} a & b \\ c & d \end{bmatrix} = ad - bc, \qquad A\vec{v} = \lambda\vec{v}")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("🧪 Laboratorio Interactivo")
        a = st.slider("a", -3.0, 3.0, 2.0, 0.5, key="m4_a")
        b = st.slider("b", -3.0, 3.0, 1.0, 0.5, key="m4_b")
        c = st.slider("c", -3.0, 3.0, 0.0, 0.5, key="m4_c")
        d = st.slider("d", -3.0, 3.0, 1.0, 0.5, key="m4_d")
        M = np.array([[a, b], [c, d]])
        det = np.linalg.det(M)
        st.metric("Determinante (Área)", f"{det:.2f}")

        eigvals, eigvecs = np.linalg.eig(M)
        vectores = [
            {"coords": tuple(M @ np.array([1, 0])), "color": "#2ECC71", "label": "î transformado", "width": 3},
            {"coords": tuple(M @ np.array([0, 1])), "color": "#E74C3C", "label": "ĵ transformado", "width": 3}
        ]
        # Mostrar eigenvectores reales
        if np.all(np.isreal(eigvals)):
            for i in range(2):
                val = np.real(eigvals[i])
                vec = np.real(eigvecs[:, i])
                st.write(f"Eigenvalor $\\lambda_{i+1} = {val:.2f}$ con dirección $[{vec[0]:.2f}, {vec[1]:.2f}]^T$")
                vectores.append({
                    "coords": tuple(vec * 2), "color": "#FFD166",
                    "label": f"Eigenvector λ={val:.2f}", "width": 3
                })
        else:
            st.info("Esta matriz tiene eigenvalores complejos (involucra una rotación pura sin líneas fijas reales).")

    with col2:
        st.plotly_chart(plot_grid_and_vectors(matrix=M, vectors=vectores, show_area=True, title="Área del Determinante y Eigenvectores", range_lim=5), use_container_width=True)

    st.divider()
    st.subheader("🎯 Mini-Reto Práctico")
    if "mod4" not in st.session_state.challenges:
        st.session_state.challenges["mod4"] = np.array([[3, 1], [0, 2]])
    ch = st.session_state.challenges["mod4"]
    det_ans = int(round(np.linalg.det(ch)))
    st.write(f"Calcula el determinante (factor de área) de $A = \\begin{{bmatrix}} {ch[0,0]} & {ch[0,1]} \\\\ {ch[1,0]} & {ch[1,1]} \\end{{bmatrix}}$:")
    r_det = st.number_input("Determinante:", value=0, step=1, key="m4_det")
    if st.button("Comprobar respuesta", key="btn_m4"):
        if r_det == det_ans:
            st.success(f"¡Correcto! El área se multiplica por {det_ans}.")
            st.session_state.progress[modulo] = True
        else:
            st.error("Recuerda la fórmula $ad - bc$, o pregúntale al Tutor IA cómo se relaciona con la diagonal.")

# ==========================================
# TUTOR IA INTEGRADO (CHAT SOCRÁTICO)
# ==========================================
st.divider()
st.subheader("🤖 Tutor IA Socrático (Gemini 2.5 Flash)")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Hazle una pregunta al tutor o pide una pista sobre el reto..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Pensando una buena pregunta guía..."):
            reply = ask_gemini_tutor(api_key, modulo, prompt, st.session_state.messages[:-1])
            st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
