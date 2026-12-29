def diagnosticar_respuesta(pregunta, respuesta):

    respuesta = respuesta.strip().lower()

    if respuesta == pregunta["correcta"].strip().lower():
        return {
            "correcta": True,
            "categoria": None,
            "explicacion": "¡Correcto! Has comprendido el procedimiento."
        }

    error = pregunta["errores"].get(respuesta)

    if error is None:
        return {
            "correcta": False,
            "categoria": "no_identificado",
            "explicacion": "No se pudo identificar el tipo de error."
        }

    return {
        "correcta": False,
        "categoria": error["categoria"],
        "explicacion": error["explicacion"]
    }