import streamlit as st
import pandas as pd

from preguntas import PREGUNTAS, RECUPERACION, COMPROBACION
from diagnostico import diagnosticar_respuesta
from database import (
    inicializar_db,
    guardar_respuesta,
    obtener_respuestas,
    obtener_estadisticas_docente,
    obtener_errores_frecuentes,
    crear_evaluacion,
    obtener_ultima_evaluacion,
    obtener_resumen_evaluaciones,
    obtener_evolucion_temas,
    obtener_errores_recurrentes,
    obtener_ultima_respuesta,
    obtener_estadisticas_recuperacion_docente,
    crear_grupo,
    obtener_grupos,
    obtener_estudiantes,
    asignar_estudiante_grupo
)

# Configuración de la aplicación
st.set_page_config(
    page_title="RAZONA",
    page_icon="🧠",
    layout="centered"
)

# Inicializar base de datos
inicializar_db()


# SELECCIÓN DEL ESPACIO DE TRABAJO

vista = st.sidebar.selectbox(
    "Selecciona tu espacio:",
    ["Estudiante", "Docente"]
)


# =====================================
# PANEL DOCENTE
# =====================================

if vista == "Docente":

    st.title("Panel docente")
    st.caption("Análisis del aprendizaje matemático")

    st.divider()
        # =====================================
    # GESTIÓN DE GRUPOS
    # =====================================

    st.subheader("Gestión de grupos")

    # CREAR GRUPO

    with st.expander("Crear un nuevo grupo"):

        with st.form("form_crear_grupo"):

            nombre_nuevo_grupo = st.text_input(
                "Nombre del grupo",
                placeholder="Ej. Cuarto Bachillerato A"
            )

            crear_grupo_enviado = st.form_submit_button(
                "Crear grupo",
                use_container_width=True
            )

        if crear_grupo_enviado:

            if not nombre_nuevo_grupo.strip():

                st.warning("Escribe un nombre para el grupo.")

            else:

                nuevo_grupo_id = crear_grupo(
                    nombre_nuevo_grupo
                )

                if nuevo_grupo_id is None:

                    st.warning(
                        "No se pudo crear el grupo. "
                        "Comprueba que el nombre no exista."
                    )

                else:

                    st.success("Grupo creado correctamente.")

    # CONSULTAR GRUPOS

    grupos = obtener_grupos()

    st.write("**Grupos registrados**")

    if grupos:

        df_grupos = pd.DataFrame(grupos)

        df_grupos = df_grupos.rename(
            columns={
                "nombre": "Grupo",
                "estudiantes": "Cantidad de estudiantes"
            }
        )

        st.dataframe(
            df_grupos[
                ["Grupo", "Cantidad de estudiantes"]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Todavía no hay grupos creados."
        )

    # ASIGNAR ESTUDIANTE

    st.write("**Asignación de estudiantes**")

    if grupos:

        nombres_grupos = [
            grupo["nombre"]
            for grupo in grupos
        ]

        nombres_grupos.append("Sin grupo")

        with st.form("form_asignar_estudiante"):

            codigo_nuevo_estudiante = st.text_input(
                "Código del estudiante",
                placeholder="Ej. EST-001"
            )

            grupo_seleccionado = st.selectbox(
                "Selecciona el grupo",
                nombres_grupos
            )

            asignar_enviado = st.form_submit_button(
                "Guardar asignación",
                use_container_width=True
            )

        if asignar_enviado:

            codigo_nuevo_estudiante = (
                codigo_nuevo_estudiante.strip()
            )

            if not codigo_nuevo_estudiante:

                st.warning(
                    "Escribe el código del estudiante."
                )

            else:

                grupo_por_nombre = {
                    grupo["nombre"]: grupo["grupo_id"]
                    for grupo in grupos
                }

                grupo_id_seleccionado = (
                    grupo_por_nombre.get(
                        grupo_seleccionado
                    )
                )

                resultado_asignacion = (
                    asignar_estudiante_grupo(
                        codigo_nuevo_estudiante,
                        grupo_id_seleccionado
                    )
                )

                if resultado_asignacion:

                    st.success(
                        "Asignación guardada correctamente."
                    )

                else:

                    st.error(
                        "No se pudo guardar la asignación."
                    )

    else:

        st.info(
            "Primero debes crear un grupo para "
            "poder asignar estudiantes."
        )

    # CONSULTAR ESTUDIANTES REGISTRADOS

    estudiantes = obtener_estudiantes()

    with st.expander("Consultar estudiantes registrados"):

        if estudiantes:

            df_estudiantes = pd.DataFrame(estudiantes)

            df_estudiantes["grupo"] = (
                df_estudiantes["grupo"].fillna("Sin grupo")
            )

            df_estudiantes = df_estudiantes.rename(
                columns={
                    "codigo_estudiante": "Código",
                    "grupo": "Grupo"
                }
            )

            st.dataframe(
                df_estudiantes[["Código", "Grupo"]],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "Todavía no hay estudiantes registrados."
            )

    st.divider()

    # FILTRAR ESTADÍSTICAS POR GRUPO

    st.subheader("Estadísticas de aprendizaje")

    opciones_grupo = [
        {
            "nombre": "Todos los grupos",
            "grupo_id": None
        }
    ]

    opciones_grupo.extend(grupos)

    grupo_seleccionado = st.selectbox(
        "Mostrar resultados de:",
        opciones_grupo,
        format_func=lambda grupo: grupo["nombre"],
        key="filtro_estadisticas_grupo"
    )

    grupo_id_filtro = grupo_seleccionado["grupo_id"]

    st.divider()

    # Obtener estadísticas generales
    estadisticas = obtener_estadisticas_docente(grupo_id_filtro)
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Estudiantes", estadisticas["estudiantes"])
    col2.metric("Intentos", estadisticas["intentos"])
    col3.metric("Correctas", estadisticas["correctas"])
    col4.metric("Incorrectas", estadisticas["incorrectas"])

    # Precisión general
    precision = estadisticas["precision"] * 100

    st.subheader("Precisión general")
    st.progress(precision / 100)

    st.write(f"Porcentaje de aciertos: {precision:.1f}%")

    st.divider()

    # DIFICULTADES FRECUENTES

    st.subheader("Dificultades más frecuentes")

    errores_docente = obtener_errores_frecuentes(grupo_id_filtro)

    if errores_docente:

        datos_errores = []

        for error in errores_docente:

            datos_errores.append({
                "Concepto": error["categoria"].replace(
                    "_", " "
                ).capitalize(),

                "Cantidad de errores": error["cantidad"]
            })

        st.dataframe(
            datos_errores,
            use_container_width=True,
            hide_index=True
        )

        # Gráfica
        st.subheader("Distribución de errores")

        df_errores = pd.DataFrame(datos_errores)

        df_errores = df_errores.set_index("Concepto")

        st.bar_chart(
            df_errores,
            y="Cantidad de errores"
        )

    else:

        st.info("Todavía no hay errores registrados.")

    st.divider()
    st.caption(
        "Las estadísticas utilizan los intentos de diagnóstico "
        "almacenados en la base de datos."
    )
        # Resultados de recuperación y comprobación

    st.subheader("Resultados de recuperación y aprendizaje")

    estadisticas_recuperacion = (
        obtener_estadisticas_recuperacion_docente(grupo_id_filtro)
    )

    if estadisticas_recuperacion:

        df_recuperacion_docente = pd.DataFrame(
            estadisticas_recuperacion
        )

        # Nombres legibles para las categorías
        df_recuperacion_docente["categoria"] = (
            df_recuperacion_docente["categoria"].map(
                lambda x: x.replace("_", " ").title()
            )
        )

        # Preparar tabla
        df_tabla_recuperacion = (
            df_recuperacion_docente[
                [
                    "categoria",
                    "estudiantes",
                    "intentos_recuperacion",
                    "comprobaciones",
                    "correctas_primer_intento",
                    "precision_primer_intento"
                ]
            ].copy()
        )

        df_tabla_recuperacion = df_tabla_recuperacion.rename(
            columns={
                "categoria": "Concepto",
                "estudiantes": "Estudiantes",
                "intentos_recuperacion": "Intentos de recuperación",
                "comprobaciones": "Comprobaciones",
                "correctas_primer_intento": "Correctas en primera comprobación",
                "precision_primer_intento": "Precisión en primera comprobación"
            }
        )

        df_tabla_recuperacion["Precisión en primera comprobación"] = (
            df_tabla_recuperacion[
               "Precisión en primera comprobación"
            ].map(
               lambda x: f"{x:.1f}%"
           )
        )

        st.write("Resumen por concepto")

        st.dataframe(
            df_tabla_recuperacion,
            use_container_width=True,
            hide_index=True
        )
        st.caption(
        "La precisión corresponde al primer intento de comprobación "
        "registrado para cada estudiante y concepto dentro de una evaluación."
        )

        # Gráfica de precisión en la comprobación
        df_grafica_recuperacion = (
            df_recuperacion_docente[
                df_recuperacion_docente["comprobaciones"] > 0
            ].copy()
        )

        if not df_grafica_recuperacion.empty:

            st.write(
                "Resultados en el primer intento "
                "de comprobación"
            )

            grafica_recuperacion = (
                df_grafica_recuperacion
                .set_index("categoria")[
                    ["precision_primer_intento"]
                ]
            )

            st.bar_chart(grafica_recuperacion)

        else:

            st.info(
                "Todavía no hay comprobaciones de aprendizaje registradas."
            )

    else:

        st.info(
            "Todavía no existen actividades de recuperación "
            "registradas."
        )



    # DETENER LA EJECUCIÓN ANTES DEL PANEL DEL ESTUDIANTE
    st.stop()


# ESPACIO DEL ESTUDIANTE

# =====================================
# PERFIL INDEPENDIENTE DEL ESTUDIANTE
# =====================================

codigo_estudiante = st.sidebar.text_input(
    "Código del estudiante",
    value="DEMO-001"
).strip()


# Comprobar que exista un código
if not codigo_estudiante:

    st.sidebar.warning("Ingresa un código de estudiante.")
    st.stop()


# Comprobar si cambió el estudiante
if (
    "codigo_activo" not in st.session_state
    or st.session_state.codigo_activo != codigo_estudiante
):

    # Crear registros independientes
    st.session_state.resultados = {}
    st.session_state.recuperacion_resultados = {}

    # Limpiar las respuestas seleccionadas anteriormente
    for pregunta in PREGUNTAS:

        st.session_state.pop(
            f"respuesta_{pregunta['id']}",
            None
        )

    for categoria in RECUPERACION:

        st.session_state.pop(
            f"recuperacion_{categoria}",
            None
        )

    # Recuperar el historial del estudiante
    # Recuperar la evaluación activa
    st.session_state.evaluacion_id = obtener_ultima_evaluacion(
        codigo_estudiante
    )

    # Recuperar respuestas de esa evaluación
    registros = obtener_respuestas(codigo_estudiante)

    registros = [
        registro for registro in registros
        if registro["evaluacion_id"] == st.session_state.evaluacion_id
]

    # Cargar los resultados anteriores
    for registro in registros:

        # Recuperar evaluaciones diagnósticas
        if registro["tipo"] == "diagnostico":

            pregunta_id = int(registro["referencia"])

            if pregunta_id not in st.session_state.resultados:

                pregunta = next(
                    (
                        p for p in PREGUNTAS
                        if p["id"] == pregunta_id
                    ),
                    None
                )

                if pregunta is not None:

                    resultado = diagnosticar_respuesta(
                        pregunta,
                        registro["respuesta"]
                    )

                    resultado["respuesta"] = registro["respuesta"]

                    st.session_state.resultados[pregunta_id] = resultado

                    st.session_state[
                        f"respuesta_{pregunta_id}"
                    ] = registro["respuesta"]

        # Recuperar resultados de recuperación
        elif registro["tipo"] == "recuperacion":

            categoria = registro["referencia"]

            if (
                categoria in RECUPERACION
                and categoria not in st.session_state.recuperacion_resultados
            ):

                st.session_state.recuperacion_resultados[
                    categoria
                ] = bool(registro["correcta"])

                st.session_state[
                    f"recuperacion_{categoria}"
                ] = registro["respuesta"]

    # Registrar el estudiante activo
    st.session_state.codigo_activo = codigo_estudiante

# =====================================
# INICIAR NUEVA EVALUACIÓN
# =====================================

if st.sidebar.button("Iniciar nueva evaluación"):

    # Limpiar resultados de la evaluación actual
    st.session_state.resultados = {}
    st.session_state.recuperacion_resultados = {}

    # Limpiar respuestas seleccionadas
    for pregunta in PREGUNTAS:
        st.session_state.pop(
            f"respuesta_{pregunta['id']}",
            None
        )

    # Limpiar respuestas de recuperación
    for categoria in RECUPERACION:
        st.session_state.pop(
            f"recuperacion_{categoria}",
            None
        )

    # Crear una nueva evaluación
    st.session_state.evaluacion_id = crear_evaluacion(
        codigo_estudiante
    )

    st.rerun()

# Inicializar el registro de resultados
if "resultados" not in st.session_state:
    st.session_state.resultados = {}

# Inicializar resultados de recuperación
if "recuperacion_resultados" not in st.session_state:
    st.session_state.recuperacion_resultados = {}
# Encabezado
st.title("RAZONA")
st.caption("Comprende. Corrige. Aprende.")

st.divider()

st.write(
    "Resuelve los ejercicios y descubre qué conceptos "
    "matemáticos necesitas reforzar."
)

# Navegación del estudiante
tab_evaluacion, tab_progreso, tab_refuerzo = st.tabs(
    [
        "📝 Evaluación",
        "📈 Mi progreso",
        "📚 Plan de refuerzo"
    ]
)
with tab_evaluacion:


    # Calcular progreso
    total_preguntas = len(PREGUNTAS)
    respondidas = len(st.session_state.resultados)

    progreso = respondidas / total_preguntas

    st.progress(progreso)

    st.caption(
        f"Preguntas respondidas: {respondidas}/{total_preguntas}"
    )

    # Seleccionar pregunta
    pregunta = st.selectbox(
        "Selecciona un ejercicio:",
        PREGUNTAS,
        format_func=lambda p: f"Pregunta {p['id']} - {p['tema']}"
    )


    # Mostrar ejercicio
    st.subheader(f"Pregunta {pregunta['id']}")
    st.write(pregunta["enunciado"])


    # Seleccionar respuesta
    respuesta = st.radio(
        "Selecciona tu respuesta:",
        pregunta["opciones"],
        index=None,
        key=f"respuesta_{pregunta['id']}"
    )


    # Comprobar respuesta
    # Comprobar y registrar respuesta
    if st.button("Comprobar respuesta", use_container_width=True):

        if respuesta is None:
            st.warning("Primero debes seleccionar una respuesta.")

        elif pregunta["id"] not in st.session_state.resultados:

            resultado = diagnosticar_respuesta(pregunta, respuesta)

            resultado["respuesta"] = respuesta

            st.session_state.resultados[pregunta["id"]] = resultado

            # Guardar en SQLite
            guardar_respuesta(
                codigo_estudiante,
                "diagnostico",
                pregunta["id"],
                pregunta["tema"],
                respuesta,
                resultado["correcta"],
                resultado["categoria"],
                st.session_state.evaluacion_id
            )

        else:
            st.info("Esta pregunta ya fue registrada.")


    # Mostrar resultado guardado
    resultado_guardado = st.session_state.resultados.get(
        pregunta["id"]
    )

    if resultado_guardado is not None:

        if resultado_guardado["correcta"]:
            st.success("¡Correcto! Has comprendido el procedimiento.")

        else:
            st.warning("Tu respuesta no es correcta.")

            if resultado_guardado["categoria"] != "no_identificado":

                categoria = resultado_guardado["categoria"].replace(
                    "_", " "
                ).capitalize()

                st.markdown(f"**Dificultad detectada:** {categoria}")

            st.info(resultado_guardado["explicacion"])


    # RESUMEN DE RESULTADOS

    if st.session_state.resultados:

        st.divider()
        st.header("Resumen de aprendizaje")

        respondidas = len(st.session_state.resultados)

        correctas = sum(
            1 for resultado in st.session_state.resultados.values()
            if resultado["correcta"]
        )

        incorrectas = respondidas - correctas

        porcentaje = round((correctas / respondidas) * 100)

        # Mostrar estadísticas
        col1, col2, col3 = st.columns(3)

        col1.metric("Respondidas", respondidas)
        col2.metric("Correctas", correctas)
        col3.metric("Incorrectas", incorrectas)

        st.subheader("Precisión")

        st.progress(porcentaje / 100)

        st.write(f"Porcentaje de aciertos: {porcentaje}%")

        # Identificar errores
        errores = {}

        for resultado in st.session_state.resultados.values():

            categoria = resultado["categoria"]

            if not resultado["correcta"] and categoria != "no_identificado":

                errores[categoria] = errores.get(categoria, 0) + 1

        st.subheader("Dificultades identificadas")

        if errores:

            for categoria, cantidad in errores.items():

                nombre = categoria.replace("_", " ").capitalize()

                st.write(f"- {nombre}: {cantidad} error(es)")

        else:
            st.success("No se han identificado dificultades.")





with tab_progreso:

    # RESUMEN GENERAL DEL PROGRESO

    st.header("Resumen de progreso")

    resumen_para_tarjetas = obtener_resumen_evaluaciones(
        codigo_estudiante
    )

    evaluaciones_con_respuestas = [
        evaluacion
        for evaluacion in resumen_para_tarjetas
        if evaluacion["preguntas_respondidas"] > 0
    ]

    if evaluaciones_con_respuestas:

        # Obtener la evaluación más reciente
        ultima = evaluaciones_con_respuestas[-1]

        total_preguntas = len(PREGUNTAS)

        total_respondidas = ultima["preguntas_respondidas"]

        total_correctas = ultima["correctas"]

        precision_actual = ultima["precision"]

        # Calcular diferencia con la evaluación anterior
        diferencia = None

        if len(evaluaciones_con_respuestas) >= 2:

            anterior = evaluaciones_con_respuestas[-2]

            diferencia = (
                precision_actual - anterior["precision"]
            )

        # Mostrar indicadores
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Precisión más reciente",
            f"{precision_actual:.1f}%",
            delta=(
                f"{diferencia:+.1f} puntos porcentuales"
                if diferencia is not None
                else None
            )
        )

        col2.metric(
            "Preguntas respondidas",
            f"{total_respondidas}/{total_preguntas}"
        )

        col3.metric(
            "Respuestas correctas",
            total_correctas
        )

        # Indicar si la evaluación está completa
        if total_respondidas < total_preguntas:

            st.info(
                "Tu evaluación más reciente todavía está en curso."
            )

        else:

            st.success(
                "Has respondido todas las preguntas "
                "de tu evaluación más reciente."
            )

        if diferencia is None:

            st.caption(
                "Completa otra evaluación para comenzar "
                "a comparar tu evolución."
            )

        else:

            st.caption(
                "La diferencia indica el cambio de precisión "
                "respecto a la evaluación anterior. "
                "No representa por sí sola una mejora causada "
                "por las actividades de recuperación."
            )

    else:

        st.info(
            "Todavía no hay evaluaciones con respuestas registradas."
        )

    st.divider()







       # HISTORIAL DE APRENDIZAJE

    st.header("Historial de aprendizaje")

    with st.expander("Consultar mis respuestas"):

        registros = obtener_respuestas(codigo_estudiante)

        if registros:

            historial = []

            for registro in registros:

                # Identificar el tipo de actividad
                tipos = {
                    "diagnostico": "Diagnóstico",
                    "recuperacion": "Recuperación",
                    "comprobacion": "Comprobación de aprendizaje"
                }

                tipo = tipos.get(
                    registro["tipo"],
                    registro["tipo"].capitalize()
                )

                # Nombre legible del ejercicio
                if registro["tipo"] == "diagnostico":

                    ejercicio = (
                        f"Pregunta {registro['referencia']}"
                    )

                elif registro["tipo"] == "recuperacion":

                    ejercicio = "Ejercicio de recuperación"

                elif registro["tipo"] == "comprobacion":

                    ejercicio = "Comprobación de aprendizaje"

                else:

                    ejercicio = str(registro["referencia"])

                # Formatear dificultad
                categoria = registro["categoria"]

                if not categoria:
                    dificultad = "No identificada"

                elif categoria == "no_identificado":
                    dificultad = "No identificada"

                else:
                    dificultad = (
                        categoria.replace("_", " ").title()
                    )

                # Formatear fecha
                fecha = pd.to_datetime(
                    registro["fecha"],
                    errors="coerce"
                )

                if pd.isna(fecha):
                    fecha_formateada = str(registro["fecha"])
                else:
                    fecha_formateada = fecha.strftime(
                        "%d/%m/%Y %H:%M"
                    )

                historial.append({

                    "Fecha": fecha_formateada,

                    "Actividad": tipo,

                    "Tema": str(
                        registro["tema"]
                    ).replace("_", " ").title(),

                    "Ejercicio": ejercicio,

                    "Respuesta": registro["respuesta"],

                    "Resultado": (
                        "Correcta"
                        if registro["correcta"]
                        else "Incorrecta"
                    ),

                    "Dificultad detectada": dificultad

                })

            df_historial = pd.DataFrame(historial)

            st.caption(
                f"Se encontraron {len(df_historial)} "
                "registros de aprendizaje, ordenados "
                "del más reciente al más antiguo."
            )

            st.dataframe(
                df_historial,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "Todavía no hay actividades registradas."
            )

    # Evolución del rendimiento entre evaluaciones

    st.subheader("Evolución del rendimiento")

    resumen_evaluaciones = obtener_resumen_evaluaciones(
        codigo_estudiante
    )

    if resumen_evaluaciones:

        df_evaluaciones = pd.DataFrame(resumen_evaluaciones)

        # Excluir evaluaciones que todavía no tienen respuestas
        df_evaluaciones = df_evaluaciones[
            df_evaluaciones["preguntas_respondidas"] > 0
        ].copy()

        if not df_evaluaciones.empty:

            # Identificar cada evaluación
            df_evaluaciones["evaluacion"] = [
                f"Evaluación {i + 1}"
                for i in range(len(df_evaluaciones))
            ]

            # Mostrar gráfica cuando existan al menos dos evaluaciones
            if len(df_evaluaciones) >= 2:

                st.write("Precisión en cada evaluación")

                grafica = df_evaluaciones.set_index("evaluacion")[
                    ["precision"]
                ]

                st.line_chart(grafica)

            else:

                st.info(
                    "Completa una segunda evaluación para poder "
                    "comparar tu rendimiento."
                )

            # Preparar tabla comparativa
            df_comparacion = df_evaluaciones[
                [
                    "evaluacion",
                    "fecha_inicio",
                    "preguntas_respondidas",
                    "correctas",
                    "incorrectas",
                    "precision"
                ]
            ].copy()

            df_comparacion["precision"] = (
                df_comparacion["precision"].map(
                    lambda x: f"{x:.1f}%"
                )
            )

            st.write("Resumen de evaluaciones")

            st.dataframe(
                df_comparacion,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "Todavía no hay respuestas de diagnóstico "
                "registradas en las evaluaciones."
            )

    else:

        st.info("Todavía no hay evaluaciones registradas.")

    # Evolución del rendimiento por tema

    st.subheader("Evolución por tema")

    resumen_temas = obtener_evolucion_temas(
        codigo_estudiante
    )

    if resumen_temas:

        df_temas = pd.DataFrame(resumen_temas)

        # Asignar número a cada evaluación
        orden_evaluaciones = (
            df_temas[
                ["evaluacion_id", "fecha_inicio"]
            ]
            .drop_duplicates()
            .sort_values("fecha_inicio")
            .reset_index(drop=True)
        )

        orden_evaluaciones["numero_evaluacion"] = range(
            1, len(orden_evaluaciones) + 1
        )

        mapa_evaluaciones = dict(
            zip(
                orden_evaluaciones["evaluacion_id"],
                orden_evaluaciones["numero_evaluacion"]
            )
        )

        df_temas["numero_evaluacion"] = (
            df_temas["evaluacion_id"].map(mapa_evaluaciones)
        )

        df_temas["evaluacion"] = (
            df_temas["numero_evaluacion"].map(
                lambda n: f"Evaluación {n}"
            )
        )

        # Gráfica comparativa por tema
        if df_temas["numero_evaluacion"].nunique() >= 2:

            st.write("Precisión por tema en cada evaluación")

            grafica_temas = df_temas.pivot(
                index="numero_evaluacion",
                columns="tema",
                values="precision"
            )

            grafica_temas.index = [
                f"Evaluación {n}"
                for n in grafica_temas.index
            ]

            st.line_chart(grafica_temas)

        else:

            st.info(
                "Completa otra evaluación para comparar "
                "el rendimiento de cada tema."
            )

        # Tabla de resultados por tema
        df_comparacion_temas = df_temas[
            [
                "evaluacion",
                "tema",
                "preguntas_respondidas",
                "correctas",
                "incorrectas",
                "precision"
            ]
        ].copy()

        df_comparacion_temas["precision"] = (
            df_comparacion_temas["precision"].map(
                lambda x: f"{x:.1f}%"
            )
        )

        st.write("Resultados por tema")

        st.dataframe(
            df_comparacion_temas,
            use_container_width=True,
            hide_index=True
        )
                 # Detección de dificultades persistentes

        st.subheader("Dificultades persistentes")

        registros_recurrentes = obtener_errores_recurrentes(
            codigo_estudiante
        )

        # Agrupar errores por categoría y evaluación
        errores_por_categoria = {}

        for registro in registros_recurrentes:

            categoria = registro["categoria"]

            if categoria not in errores_por_categoria:
                errores_por_categoria[categoria] = {}

            errores_por_categoria[categoria][
                registro["evaluacion_id"]
            ] = registro["frecuencia"]

        dificultades_persistentes = []

        # Obtener las categorías presentes en ambas evaluaciones
        for categoria, evaluaciones in errores_por_categoria.items():

            if len(evaluaciones) == 2:

                # Ordenar las evaluaciones cronológicamente
                evaluaciones_ordenadas = sorted(
                    evaluaciones.items(),
                    key=lambda item: next(
                        (
                            i for i, evaluacion_id
                            in enumerate(
                                orden_evaluaciones["evaluacion_id"]
                            )
                            if evaluacion_id == item[0]
                        ),
                        -1
                    )
                )

                dificultades_persistentes.append({

                    "Concepto": categoria.replace(
                        "_", " "
                    ).title(),

                    "Errores en evaluación anterior":
                        evaluaciones_ordenadas[0][1],

                    "Errores en evaluación reciente":
                        evaluaciones_ordenadas[1][1]

                })

        if dificultades_persistentes:

            st.write(
                "Se encontraron categorías de error presentes "
                "en las dos evaluaciones más recientes:"
            )

            df_dificultades = pd.DataFrame(
                dificultades_persistentes
            )

            st.dataframe(
                df_dificultades,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success(
                "No se detectaron categorías de error repetidas "
                "en las dos evaluaciones más recientes."
            )

        st.caption(
            "Una categoría se considera recurrente cuando aparece "
            "como error en ambas evaluaciones diagnósticas más recientes. "
            "Es un indicador orientativo, no un diagnóstico definitivo."
        )



    else:

        st.info(
            "Todavía no hay respuestas de diagnóstico "
            "registradas para comparar por tema."
        )



# =====================================
# PESTAÑA: PLAN DE REFUERZO
# =====================================

with tab_refuerzo:

    st.header("Tu plan de refuerzo")

    st.caption(
        "Practica los conceptos que necesitas fortalecer "
        "y comprueba lo que has aprendido."
    )

    # 1. Errores de la evaluación actual
    categorias_actuales = {
        resultado["categoria"]
        for resultado in st.session_state.resultados.values()
        if (
            not resultado["correcta"]
            and resultado["categoria"] in RECUPERACION
        )
    }

    # 2. Errores que se repiten en evaluaciones recientes
    registros_recurrentes = obtener_errores_recurrentes(
        codigo_estudiante
    )

    evaluaciones_por_categoria = {}

    for registro in registros_recurrentes:

        categoria = registro["categoria"]

        if categoria in RECUPERACION:

            if categoria not in evaluaciones_por_categoria:
                evaluaciones_por_categoria[categoria] = set()

            evaluaciones_por_categoria[categoria].add(
                registro["evaluacion_id"]
            )

    categorias_recurrentes = {
        categoria
        for categoria, evaluaciones in evaluaciones_por_categoria.items()
        if len(evaluaciones) >= 2
    }

    # 3. Unificar recomendaciones sin repetir categorías
    categorias_recomendadas = sorted(
        categorias_actuales | categorias_recurrentes
    )

    if not categorias_recomendadas:

        st.info(
            "Todavía no hay ejercicios de refuerzo recomendados. "
            "Completa una evaluación para recibir recomendaciones."
        )

    else:

        st.write(
            f"Tienes {len(categorias_recomendadas)} "
            "concepto(s) para reforzar."
        )

        for categoria in categorias_recomendadas:

            ejercicio = RECUPERACION[categoria]
            ejercicio_comprobacion = COMPROBACION[categoria]

            clave = (
                f"{st.session_state.evaluacion_id}_{categoria}"
            )

            with st.container(border=True):

                nombre = categoria.replace("_", " ").title()

                st.subheader(nombre)

                # Recuperar el intento más reciente de recuperación
                ultimo_recuperacion = obtener_ultima_respuesta(
                    codigo_estudiante,
                    "recuperacion",
                    f"plan_{categoria}",
                    st.session_state.evaluacion_id
                )

                # Compatibilidad con recuperaciones anteriores
                # que utilizaban la referencia de la categoría
                if ultimo_recuperacion is None:

                    ultimo_recuperacion = obtener_ultima_respuesta(
                        codigo_estudiante,
                        "recuperacion",
                        categoria,
                        st.session_state.evaluacion_id
                    )

                # =================================
                # ACTIVIDAD DE RECUPERACIÓN
                # =================================

                if (
                    ultimo_recuperacion is None
                    or not ultimo_recuperacion["correcta"]
                ):

                    st.markdown("**Actividad de recuperación**")

                    if ultimo_recuperacion is not None:

                        st.warning(
                            "La respuesta anterior no fue correcta. "
                            "Revisa la explicación e inténtalo nuevamente."
                        )

                        st.info(ejercicio["explicacion"])

                    respuesta = st.radio(
                        ejercicio["enunciado"],
                        ejercicio["opciones"],
                        index=None,
                        key=f"plan_recuperacion_{clave}"
                    )

                    if st.button(
                        "Comprobar recuperación",
                        key=f"plan_comprobar_recuperacion_{clave}",
                        use_container_width=True
                    ):

                        if respuesta is None:

                            st.warning("Selecciona una respuesta.")

                        else:

                            correcta = (
                                respuesta == ejercicio["correcta"]
                            )

                            guardar_respuesta(
                                codigo_estudiante,
                                "recuperacion",
                                f"plan_{categoria}",
                                categoria,
                                respuesta,
                                correcta,
                                categoria,
                                st.session_state.evaluacion_id
                            )

                            st.rerun()

                # =================================
                # COMPROBACIÓN DE APRENDIZAJE
                # =================================

                else:

                    st.success(
                        "¡Actividad de recuperación completada!"
                    )

                    st.info(ejercicio["explicacion"])

                    st.markdown("**Comprobación de aprendizaje**")

                    ultimo_comprobacion = obtener_ultima_respuesta(
                        codigo_estudiante,
                        "comprobacion",
                        f"comprobacion_{categoria}",
                        st.session_state.evaluacion_id
                    )

                    if (
                        ultimo_comprobacion is not None
                        and ultimo_comprobacion["correcta"]
                    ):

                        st.success(
                            "¡Excelente! Aplicaste el concepto "
                            "en un ejercicio diferente."
                        )

                        st.info(
                            ejercicio_comprobacion["explicacion"]
                        )

                    else:

                        if ultimo_comprobacion is not None:

                            st.warning(
                                "Todavía necesitas reforzar este concepto. "
                                "Revisa la explicación e inténtalo nuevamente."
                            )

                            st.info(
                                ejercicio_comprobacion["explicacion"]
                            )

                        respuesta_comprobacion = st.radio(
                            ejercicio_comprobacion["enunciado"],
                            ejercicio_comprobacion["opciones"],
                            index=None,
                            key=f"plan_comprobacion_{clave}"
                        )

                        if st.button(
                            "Comprobar aprendizaje",
                            key=f"plan_comprobar_aprendizaje_{clave}",
                            use_container_width=True
                        ):

                            if respuesta_comprobacion is None:

                                st.warning(
                                    "Selecciona una respuesta."
                                )

                            else:

                                guardar_respuesta(
                                    codigo_estudiante,
                                    "comprobacion",
                                    f"comprobacion_{categoria}",
                                    categoria,
                                    respuesta_comprobacion,
                                    (
                                        respuesta_comprobacion
                                        == ejercicio_comprobacion["correcta"]
                                    ),
                                    categoria,
                                    st.session_state.evaluacion_id
                                )

                                st.rerun()