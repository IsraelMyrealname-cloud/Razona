from preguntas import PREGUNTAS, RECUPERACION, COMPROBACION
from diagnostico import diagnosticar_respuesta


def verificar_diagnostico():

    errores = []
    categorias_diagnosticadas = set()

    total_preguntas = 0
    total_respuestas = 0

    print("\n===== VERIFICACIÓN DEL MOTOR RAZONA =====")

    # 1. Comprobar preguntas diagnósticas
    for numero, pregunta in enumerate(PREGUNTAS, start=1):

        total_preguntas += 1

        if "correcta" not in pregunta or "errores" not in pregunta:

            errores.append(
                f"Pregunta {numero}: faltan campos necesarios."
            )
            continue

        resultado = diagnosticar_respuesta(
            pregunta,
            pregunta["correcta"]
        )

        if resultado["correcta"] is not True:

            errores.append(
                f"Pregunta {numero}: la respuesta correcta "
                "no fue reconocida."
            )

        # Comprobar cada respuesta incorrecta
        for respuesta, error_esperado in pregunta["errores"].items():

            total_respuestas += 1

            resultado = diagnosticar_respuesta(
                pregunta,
                respuesta
            )

            categoria_esperada = error_esperado["categoria"]

            categorias_diagnosticadas.add(
                categoria_esperada
            )

            if resultado["correcta"] is not False:

                errores.append(
                    f"Pregunta {numero}: la respuesta "
                    f"'{respuesta}' no fue reconocida como incorrecta."
                )

            elif resultado["categoria"] != categoria_esperada:

                errores.append(
                    f"Pregunta {numero}: categoría incorrecta "
                    f"para '{respuesta}'."
                )

            if "opciones" in pregunta:

                opciones_normalizadas = [
                    opcion.strip().lower()
                    for opcion in pregunta["opciones"]
                ]

                if respuesta.strip().lower() not in opciones_normalizadas:

                    errores.append(
                        f"Pregunta {numero}: la respuesta "
                        f"'{respuesta}' no está en las opciones."
                    )

        if (
            "opciones" in pregunta
            and pregunta["correcta"] not in pregunta["opciones"]
        ):

            errores.append(
                f"Pregunta {numero}: la respuesta correcta "
                "no aparece entre las opciones."
            )

    # 2. Comprobar categorías y ejercicios de recuperación
    categorias_recuperacion = set(RECUPERACION.keys())
    categorias_comprobacion = set(COMPROBACION.keys())

    sin_recuperacion = (
        categorias_diagnosticadas - categorias_recuperacion
    )

    sin_diagnostico = (
        categorias_recuperacion - categorias_diagnosticadas
    )

    sin_comprobacion = (
        categorias_recuperacion - categorias_comprobacion
    )

    sin_recuperacion_diccionario = (
        categorias_comprobacion - categorias_recuperacion
    )

    for categoria in sin_recuperacion:

        errores.append(
            f"No existe ejercicio de recuperación para: {categoria}"
        )

    for categoria in sin_diagnostico:

        errores.append(
            f"Existe recuperación sin categoría diagnóstica: {categoria}"
        )

    for categoria in sin_comprobacion:

        errores.append(
            f"Falta ejercicio de comprobación para: {categoria}"
        )

    for categoria in sin_recuperacion_diccionario:

        errores.append(
            f"Existe comprobación sin recuperación para: {categoria}"
        )

    # 3. Comprobar estructura de los ejercicios
    for nombre_banco, banco in [
        ("RECUPERACION", RECUPERACION),
        ("COMPROBACION", COMPROBACION)
    ]:

        for categoria, ejercicio in banco.items():

            campos = [
                "enunciado",
                "opciones",
                "correcta",
                "explicacion"
            ]

            for campo in campos:

                if campo not in ejercicio:

                    errores.append(
                        f"{nombre_banco} - {categoria}: "
                        f"falta el campo '{campo}'."
                    )

            if "opciones" in ejercicio and "correcta" in ejercicio:

                opciones = ejercicio["opciones"]

                if ejercicio["correcta"] not in opciones:

                    errores.append(
                        f"{nombre_banco} - {categoria}: "
                        "la respuesta correcta no está entre las opciones."
                    )

                if len(opciones) != len(set(opciones)):

                    errores.append(
                        f"{nombre_banco} - {categoria}: "
                        "hay opciones duplicadas."
                    )

    # 4. Mostrar resultados
    print(f"\nPreguntas revisadas: {total_preguntas}")
    print(f"Respuestas incorrectas probadas: {total_respuestas}")
    print(f"Categorías identificadas: {len(categorias_diagnosticadas)}")
    print(f"Ejercicios de recuperación: {len(RECUPERACION)}")
    print(f"Ejercicios de comprobación: {len(COMPROBACION)}")

    if errores:

        print(f"\nSE ENCONTRARON {len(errores)} PROBLEMAS:\n")

        for numero, error in enumerate(errores, start=1):

            print(f"{numero}. {error}")

        print("\nVERIFICACIÓN NO SUPERADA.")

        raise SystemExit(1)

    else:

        print("\nTODAS LAS PRUEBAS FUERON SUPERADAS.")
        print("El motor y los bancos de ejercicios son coherentes.")


if __name__ == "__main__":

    verificar_diagnostico()