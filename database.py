import sqlite3
import uuid

from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

# Ubicación de la base de datos
DB_PATH = Path(__file__).parent / "razona.db"

@contextmanager
def conectar_db():

    conexion = sqlite3.connect(
        DB_PATH,
        timeout=30
    )

    try:

        conexion.execute("PRAGMA foreign_keys = ON")

        yield conexion

        conexion.commit()

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()




def inicializar_db():

    with conectar_db() as conexion:

        # Tabla de respuestas
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS respuestas (

                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo_estudiante TEXT NOT NULL,
                tipo TEXT NOT NULL,
                referencia TEXT NOT NULL,
                tema TEXT NOT NULL,
                respuesta TEXT NOT NULL,
                correcta INTEGER NOT NULL,
                categoria TEXT,
                fecha TEXT NOT NULL

            )
        """)

        # Tabla de evaluaciones
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS evaluaciones (

                evaluacion_id TEXT PRIMARY KEY,
                codigo_estudiante TEXT NOT NULL,
                fecha_inicio TEXT NOT NULL,
                grupo_id INTEGER

            )
        """)

        # Comprobar si respuestas tiene evaluacion_id
        columnas = {
            fila[1]
            for fila in conexion.execute(
                "PRAGMA table_info(respuestas)"
            ).fetchall()
        }

        if "evaluacion_id" not in columnas:

            conexion.execute("""
                ALTER TABLE respuestas
                ADD COLUMN evaluacion_id TEXT
            """)

        # Tabla de grupos
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS grupos (

                grupo_id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                fecha_creacion TEXT NOT NULL

            )
        """)

        # Tabla de estudiantes
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS estudiantes (

                codigo_estudiante TEXT PRIMARY KEY,
                grupo_id INTEGER,
                fecha_registro TEXT NOT NULL,

                FOREIGN KEY (grupo_id)
                    REFERENCES grupos(grupo_id)

            )
        """)

        # Comprobar si evaluaciones tiene grupo_id
        columnas_evaluaciones = {
            fila[1]
            for fila in conexion.execute(
                "PRAGMA table_info(evaluaciones)"
            ).fetchall()
        }

        if "grupo_id" not in columnas_evaluaciones:

            conexion.execute("""
                ALTER TABLE evaluaciones
                ADD COLUMN grupo_id INTEGER
            """)

        # Registrar estudiantes que ya tienen historial
        conexion.execute("""
            INSERT OR IGNORE INTO estudiantes (
                codigo_estudiante,
                grupo_id,
                fecha_registro
            )

            SELECT
                codigo_estudiante,
                NULL,
                MIN(fecha_registro)

            FROM (

                SELECT
                    codigo_estudiante,
                    fecha_inicio AS fecha_registro
                FROM evaluaciones

                UNION ALL

                SELECT
                    codigo_estudiante,
                    fecha AS fecha_registro
                FROM respuestas

            ) AS registros

            WHERE
                codigo_estudiante IS NOT NULL
                AND TRIM(codigo_estudiante) != ''

            GROUP BY codigo_estudiante
        """)

# Guardar una respuesta
def guardar_respuesta(
    codigo_estudiante,
    tipo,
    referencia,
    tema,
    respuesta,
    correcta,
    categoria,
    evaluacion_id
):

    with conectar_db() as conexion:

        conexion.execute("""
            INSERT INTO respuestas (
                codigo_estudiante,
                tipo,
                referencia,
                tema,
                respuesta,
                correcta,
                categoria,
                fecha,
                evaluacion_id
            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (

            codigo_estudiante,
            tipo,
            str(referencia),
            tema,
            respuesta,
            int(correcta),
            categoria,
            datetime.now().isoformat(timespec="seconds"),
            evaluacion_id

        ))

def obtener_respuestas(codigo_estudiante):

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                tipo,
                referencia,
                tema,
                respuesta,
                correcta,
                categoria,
                fecha,
                evaluacion_id

            FROM respuestas

            WHERE codigo_estudiante = ?

            ORDER BY fecha DESC, id DESC

        """, (codigo_estudiante,))

        return [dict(fila) for fila in cursor.fetchall()]

def obtener_estadisticas_docente(grupo_id=None):

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                COUNT(DISTINCT r.codigo_estudiante) AS estudiantes,
                COUNT(*) AS intentos,
                COALESCE(SUM(r.correcta), 0) AS correctas,
                COALESCE(SUM(r.correcta = 0), 0) AS incorrectas,
                COALESCE(AVG(r.correcta), 0) AS precision

            FROM respuestas r

            LEFT JOIN evaluaciones e
                ON r.evaluacion_id = e.evaluacion_id

            WHERE r.tipo = 'diagnostico'
            AND (? IS NULL OR e.grupo_id = ?)
        """, (grupo_id, grupo_id))

        return dict(cursor.fetchone())


def obtener_errores_frecuentes(grupo_id=None):

    with conectar_db() as conexion:

        cursor = conexion.execute("""
            SELECT
                r.categoria,
                COUNT(*) AS cantidad

            FROM respuestas r

            LEFT JOIN evaluaciones e
                ON r.evaluacion_id = e.evaluacion_id

            WHERE r.tipo = 'diagnostico'
            AND r.correcta = 0
            AND r.categoria IS NOT NULL
            AND (? IS NULL OR e.grupo_id = ?)

            GROUP BY r.categoria

            ORDER BY cantidad DESC
        """, (grupo_id, grupo_id))

        return [
            {
                "categoria": fila[0],
                "cantidad": fila[1]
            }
            for fila in cursor.fetchall()
        ]

def obtener_rendimiento_estudiantes():

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                codigo_estudiante,
                COUNT(*) AS respondidas,
                SUM(correcta) AS correctas,
                COUNT(*) - SUM(correcta) AS incorrectas,
                AVG(correcta) * 100 AS precision

            FROM respuestas

            WHERE tipo = 'diagnostico'

            GROUP BY codigo_estudiante

            ORDER BY precision ASC
        """)

        return [dict(fila) for fila in cursor.fetchall()]


def crear_evaluacion(codigo_estudiante):

    evaluacion_id = uuid.uuid4().hex

    with conectar_db() as conexion:

        # Registrar al estudiante si todavía no existe
        conexion.execute("""
            INSERT OR IGNORE INTO estudiantes (
                codigo_estudiante,
                grupo_id,
                fecha_registro
            )

            VALUES (?, NULL, ?)
        """, (
            codigo_estudiante,
            datetime.now().isoformat(timespec="seconds")
        ))

        # Consultar su grupo actual
        resultado = conexion.execute("""
            SELECT grupo_id
            FROM estudiantes
            WHERE codigo_estudiante = ?
        """, (codigo_estudiante,)).fetchone()

        grupo_id = resultado[0] if resultado else None

        # Crear evaluación conservando el grupo
        conexion.execute("""
            INSERT INTO evaluaciones (
                evaluacion_id,
                codigo_estudiante,
                fecha_inicio,
                grupo_id
            )

            VALUES (?, ?, ?, ?)
        """, (
            evaluacion_id,
            codigo_estudiante,
            datetime.now().isoformat(timespec="seconds"),
            grupo_id
        ))

    return evaluacion_id


def obtener_ultima_evaluacion(codigo_estudiante):

    with conectar_db() as conexion:

        cursor = conexion.execute("""
            SELECT evaluacion_id
            FROM evaluaciones
            WHERE codigo_estudiante = ?
            ORDER BY fecha_inicio DESC
            LIMIT 1
        """, (codigo_estudiante,))

        resultado = cursor.fetchone()

    if resultado:
        return resultado[0]

    return crear_evaluacion(codigo_estudiante)



def obtener_resumen_evaluaciones(codigo_estudiante):

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                e.evaluacion_id,
                e.fecha_inicio,

                COUNT(r.id) AS preguntas_respondidas,

                COALESCE(
                    SUM(CASE WHEN r.correcta = 1 THEN 1 ELSE 0 END),
                    0
                ) AS correctas,

                COALESCE(
                    SUM(CASE WHEN r.correcta = 0 THEN 1 ELSE 0 END),
                    0
                ) AS incorrectas

            FROM evaluaciones e

            LEFT JOIN respuestas r
                ON e.evaluacion_id = r.evaluacion_id
                AND r.tipo = 'diagnostico'

            WHERE e.codigo_estudiante = ?

            GROUP BY e.evaluacion_id, e.fecha_inicio

            ORDER BY e.fecha_inicio ASC
        """, (codigo_estudiante,))

        evaluaciones = [
            dict(fila) for fila in cursor.fetchall()
        ]

        for evaluacion in evaluaciones:

            total = evaluacion["preguntas_respondidas"]

            evaluacion["precision"] = (
                evaluacion["correctas"] / total * 100
                if total > 0 else 0
            )

        return evaluaciones


def obtener_evolucion_temas(codigo_estudiante):

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                e.evaluacion_id,
                e.fecha_inicio,
                r.tema,

                COUNT(r.id) AS preguntas_respondidas,

                SUM(
                    CASE WHEN r.correcta = 1 THEN 1 ELSE 0 END
                ) AS correctas,

                SUM(
                    CASE WHEN r.correcta = 0 THEN 1 ELSE 0 END
                ) AS incorrectas

            FROM evaluaciones e

            INNER JOIN respuestas r
                ON e.evaluacion_id = r.evaluacion_id

            WHERE
                e.codigo_estudiante = ?
                AND r.tipo = 'diagnostico'

            GROUP BY
                e.evaluacion_id,
                e.fecha_inicio,
                r.tema

            ORDER BY
                e.fecha_inicio ASC,
                r.tema ASC
        """, (codigo_estudiante,))

        resultados = [
            dict(fila) for fila in cursor.fetchall()
        ]

        for resultado in resultados:

            total = resultado["preguntas_respondidas"]

            resultado["precision"] = (
                resultado["correctas"] / total * 100
                if total > 0 else 0
            )

        return resultados


def obtener_errores_recurrentes(codigo_estudiante):

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            WITH ultimas_evaluaciones AS (

                SELECT e.evaluacion_id

                FROM evaluaciones e

                WHERE
                    e.codigo_estudiante = ?

                    AND EXISTS (
                        SELECT 1
                        FROM respuestas r
                        WHERE
                            r.evaluacion_id = e.evaluacion_id
                            AND r.codigo_estudiante = e.codigo_estudiante
                            AND r.tipo = 'diagnostico'
                    )

                ORDER BY e.fecha_inicio DESC
                LIMIT 2
            )

            SELECT
                r.evaluacion_id,
                r.categoria,
                COUNT(r.id) AS frecuencia

            FROM respuestas r

            INNER JOIN ultimas_evaluaciones e
                ON r.evaluacion_id = e.evaluacion_id

            WHERE
                r.codigo_estudiante = ?
                AND r.tipo = 'diagnostico'
                AND r.correcta = 0
                AND r.categoria IS NOT NULL
                AND r.categoria != 'no_identificado'

            GROUP BY
                r.evaluacion_id,
                r.categoria

            ORDER BY r.categoria ASC

        """, (codigo_estudiante, codigo_estudiante))

        return [
            dict(fila)
            for fila in cursor.fetchall()
        ]

def obtener_ultima_respuesta(
    codigo_estudiante,
    tipo,
    referencia,
    evaluacion_id
):

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                respuesta,
                correcta,
                fecha

            FROM respuestas

            WHERE
                codigo_estudiante = ?
                AND tipo = ?
                AND referencia = ?
                AND evaluacion_id = ?

            ORDER BY id DESC
            LIMIT 1
        """, (
            codigo_estudiante,
            tipo,
            referencia,
            evaluacion_id
        ))

        fila = cursor.fetchone()

        return dict(fila) if fila else None


def obtener_estadisticas_recuperacion_docente(grupo_id=None):

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            WITH respuestas_filtradas AS (

                SELECT r.*

                FROM respuestas r

                LEFT JOIN evaluaciones e
                    ON r.evaluacion_id = e.evaluacion_id

                WHERE (? IS NULL OR e.grupo_id = ?)

            ),

            categorias AS (

                SELECT DISTINCT categoria

                FROM respuestas_filtradas

                WHERE tipo IN ('recuperacion', 'comprobacion')
                AND categoria IS NOT NULL

            ),

            primeras_comprobaciones AS (

                SELECT r.*

                FROM respuestas_filtradas r

                WHERE r.tipo = 'comprobacion'
                AND r.evaluacion_id IS NOT NULL

                AND r.id = (

                    SELECT MIN(r2.id)

                    FROM respuestas_filtradas r2

                    WHERE
                        r2.codigo_estudiante = r.codigo_estudiante
                        AND r2.evaluacion_id = r.evaluacion_id
                        AND r2.tipo = r.tipo
                        AND r2.referencia = r.referencia

                )

            )

            SELECT

                c.categoria,

                (
                    SELECT COUNT(DISTINCT r.codigo_estudiante)

                    FROM respuestas_filtradas r

                    WHERE
                        r.tipo = 'recuperacion'
                        AND r.categoria = c.categoria

                ) AS estudiantes,

                (
                    SELECT COUNT(r.id)

                    FROM respuestas_filtradas r

                    WHERE
                        r.tipo = 'recuperacion'
                        AND r.categoria = c.categoria

                ) AS intentos_recuperacion,

                (
                    SELECT COUNT(pc.id)

                    FROM primeras_comprobaciones pc

                    WHERE pc.categoria = c.categoria

                ) AS comprobaciones,

                (
                    SELECT COALESCE(SUM(pc.correcta), 0)

                    FROM primeras_comprobaciones pc

                    WHERE pc.categoria = c.categoria

                ) AS correctas_primer_intento

            FROM categorias c

            ORDER BY c.categoria ASC

        """, (grupo_id, grupo_id))

        resultados = [
            dict(fila)
            for fila in cursor.fetchall()
        ]

        for resultado in resultados:

            total = resultado["comprobaciones"]

            resultado["precision_primer_intento"] = (
                resultado["correctas_primer_intento"] / total * 100
                if total > 0 else 0
            )

        return resultados

    
# =====================================
# GESTIÓN DE GRUPOS
# =====================================

def crear_grupo(nombre):

    nombre = nombre.strip()

    if not nombre:
        return None

    try:

        with conectar_db() as conexion:

            cursor = conexion.execute("""
                INSERT INTO grupos (
                    nombre,
                    fecha_creacion
                )

                VALUES (?, ?)
            """, (
                nombre,
                datetime.now().isoformat(timespec="seconds")
            ))

            return cursor.lastrowid

    except sqlite3.IntegrityError:

        # El nombre del grupo ya existe
        return None


def obtener_grupos():

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                g.grupo_id,
                g.nombre,
                COUNT(e.codigo_estudiante) AS estudiantes

            FROM grupos g

            LEFT JOIN estudiantes e
                ON g.grupo_id = e.grupo_id

            GROUP BY
                g.grupo_id,
                g.nombre

            ORDER BY g.nombre ASC
        """)

        return [
            dict(fila)
            for fila in cursor.fetchall()
        ]


def obtener_estudiantes():

    with conectar_db() as conexion:

        conexion.row_factory = sqlite3.Row

        cursor = conexion.execute("""
            SELECT
                e.codigo_estudiante,
                e.grupo_id,
                g.nombre AS grupo

            FROM estudiantes e

            LEFT JOIN grupos g
                ON e.grupo_id = g.grupo_id

            ORDER BY e.codigo_estudiante ASC
        """)

        return [
            dict(fila)
            for fila in cursor.fetchall()
        ]


def asignar_estudiante_grupo(codigo_estudiante, grupo_id):

    codigo_estudiante = codigo_estudiante.strip()

    if not codigo_estudiante:
        return False

    with conectar_db() as conexion:

        # Comprobar que el grupo exista
        if grupo_id is not None:

            grupo = conexion.execute("""
                SELECT grupo_id
                FROM grupos
                WHERE grupo_id = ?
            """, (grupo_id,)).fetchone()

            if grupo is None:
                return False

        # Registrar al estudiante si todavía no existe
        conexion.execute("""
            INSERT OR IGNORE INTO estudiantes (
                codigo_estudiante,
                grupo_id,
                fecha_registro
            )

            VALUES (?, ?, ?)
        """, (
            codigo_estudiante,
            grupo_id,
            datetime.now().isoformat(timespec="seconds")
        ))

        # Asignar o cambiar su grupo
        conexion.execute("""
            UPDATE estudiantes

            SET grupo_id = ?

            WHERE codigo_estudiante = ?
        """, (
            grupo_id,
            codigo_estudiante
        ))

    return True