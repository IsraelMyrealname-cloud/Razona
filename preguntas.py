PREGUNTAS = [

    # PREGUNTA 1: Propiedad distributiva
    {
        "id": 1,
        "tema": "Propiedad distributiva",

        "enunciado": (
            "Dada 3(x + 2) = 15, "
            "¿cuál es la expresión equivalente después "
            "de aplicar la propiedad distributiva?"
        ),

        "opciones": [
            "3x + 2 = 15",
            "3x + 6 = 15",
            "3x + 5 = 15"
        ],

        "correcta": "3x + 6 = 15",

        "errores": {
            "3x + 2 = 15": {
                "categoria": "propiedad_distributiva",
                "explicacion": (
                    "Multiplicaste el 3 por x, "
                    "pero olvidaste multiplicarlo por 2."
                )
            },

            "3x + 5 = 15": {
                "categoria": "propiedad_distributiva",
                "explicacion": (
                    "Sumaste los términos dentro del paréntesis "
                    "en lugar de multiplicar cada uno por 3."
                )
            }
        }
    },

    # PREGUNTA 2: Operaciones inversas
    {
        "id": 2,
        "tema": "Operaciones inversas",

        "enunciado": (
            "En la ecuación x - 5 = 12, "
            "¿qué operación permite despejar x?"
        ),

        "opciones": [
            "Sumar 5 a ambos lados",
            "Restar 5 a ambos lados",
            "Multiplicar ambos lados por 5"
        ],

        "correcta": "Sumar 5 a ambos lados",

        "errores": {
            "restar 5 a ambos lados": {
                "categoria": "operaciones_inversas",
                "explicacion": (
                    "Para eliminar la resta de 5, "
                    "se debe sumar 5 a ambos lados."
                )
            },

            "multiplicar ambos lados por 5": {
                "categoria": "operaciones_inversas",
                "explicacion": (
                    "Multiplicar por 5 no elimina la resta. "
                    "Se necesita utilizar la operación inversa."
                )
            }
        }
    },

    # PREGUNTA 3: Términos semejantes
    {
        "id": 3,
        "tema": "Términos semejantes",

        "enunciado": (
            "¿Cuál es la simplificación correcta "
            "de 4x + 3 + 2x?"
        ),

        "opciones": [
            "6x + 3",
            "9x",
            "4x + 5"
        ],

        "correcta": "6x + 3",

        "errores": {
            "9x": {
                "categoria": "terminos_semejantes",
                "explicacion": (
                    "Combinaste todos los términos como si fueran "
                    "semejantes. El 3 es una constante y no puede "
                    "sumarse directamente con los términos que contienen x."
                )
            },

            "4x + 5": {
                "categoria": "terminos_semejantes",
                "explicacion": (
                    "Trataste 2x como si fuera una constante. "
                    "Solo pueden combinarse términos con la misma "
                    "parte literal y los mismos exponentes."
                )
            }
        }
    }

]


RECUPERACION = {

    "propiedad_distributiva": {
        "enunciado": "Desarrolla 4(y + 3):",

        "opciones": [
            "4y + 3",
            "4y + 12",
            "y + 12"
        ],

        "correcta": "4y + 12",

        "explicacion": (
            "El 4 debe multiplicar tanto a y como a 3."
        )
    },

    "operaciones_inversas": {
        "enunciado": "En x + 7 = 19, ¿qué operación permite despejar x?",

        "opciones": [
            "Sumar 7 a ambos lados",
            "Restar 7 a ambos lados",
            "Multiplicar ambos lados por 7"
        ],

        "correcta": "Restar 7 a ambos lados",

        "explicacion": (
            "Para eliminar la suma de 7, "
            "se debe restar 7 a ambos lados."
        )
    },

    "terminos_semejantes": {
        "enunciado": "Simplifica 5a + 2 + 3a:",

        "opciones": [
            "8a + 2",
            "10a",
            "5a + 5"
        ],

        "correcta": "8a + 2",

        "explicacion": (
            "Se suman los coeficientes de los términos "
            "que tienen la misma variable. "
            "La constante permanece separada."
        )
    }

}

COMPROBACION = {

    "propiedad_distributiva": {
        "enunciado": "Desarrolla 5(x + 2):",

        "opciones": [
            "5x + 2",
            "5x + 10",
            "x + 10"
        ],

        "correcta": "5x + 10",

        "explicacion": (
            "El 5 multiplica a cada término dentro "
            "del paréntesis: 5 por x y 5 por 2."
        )
    },

    "operaciones_inversas": {
        "enunciado": "En x - 6 = 14, ¿qué operación permite despejar x?",

        "opciones": [
            "Restar 6 a ambos lados",
            "Sumar 6 a ambos lados",
            "Multiplicar ambos lados por 6"
        ],

        "correcta": "Sumar 6 a ambos lados",

        "explicacion": (
            "Para eliminar la resta de 6, se debe "
            "sumar 6 a ambos lados de la ecuación."
        )
    },

    "terminos_semejantes": {
        "enunciado": "Simplifica 7b + 4 + 2b:",

        "opciones": [
            "9b + 4",
            "13b",
            "7b + 6"
        ],

        "correcta": "9b + 4",

        "explicacion": (
            "Se suman los coeficientes de los términos "
            "con la misma variable: 7b + 2b = 9b. "
            "La constante 4 permanece separada."
        )
    }

}