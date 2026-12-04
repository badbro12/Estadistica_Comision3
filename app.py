"""
Servidor Web Flask — Comisión 3: Procesamiento de Datos y Software
Tema: Medidas de Asociación o Dependencia entre Dos Variables con Escala Ordinal
Estadística I — Semestre II 2026

Integra:
  - Marco Teórico (Comisión 1)
  - Fórmulas F1–F61 completas (Comisión 2)
  - Cruce dinámico de CSVs, entrada manual interactiva y visualización (Comisión 3)
  - Enunciados prácticos con solución oculta/visible (pase a Comisión 4)
"""

import csv
import io
import mimetypes
import os
import pandas as pd
from flask import Flask, Response, jsonify, render_template, request

# Corrección para Windows: evita que el registro sirva .css como text/plain
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("application/javascript", ".js")

from primera_prueba import (
    cargar_variable,
    construir_tabla_contingencia,
    cruzar_variables_one_hot,
    es_csv_one_hot,
    resumen_tabla,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_DIR = os.path.join(BASE_DIR, "archivo_csv")

NOMBRES_BONITOS = {
    "nivel_educativo.csv": "Nivel Educativo",
    "nivel_ingresos.csv": "Nivel de Ingresos",
    "tipo_empleo.csv": "Tipo de Empleo",
    "carga_laboral.csv": "Carga Laboral",
    "nivel_estres.csv": "Nivel de Estrés",
    "nivel_satisfaccion_laboral.csv": "Satisfacción Laboral",
}

CASOS_RAPIDOS = [
    {
        "id": "csv_edu_ing",
        "tipo": "cruce_csv",
        "var_x": "nivel_educativo.csv",
        "var_y": "nivel_ingresos.csv",
        "titulo": "Educación × Ingresos (CSV Equipo)",
        "descripcion": "Cruce dinámico 8×3 de sus archivos CSV (n = 50). Asociación positiva fuerte.",
        "badge": "CSV 8×3 (+)",
    },
    {
        "id": "csv_edu_emp",
        "tipo": "cruce_csv",
        "var_x": "nivel_educativo.csv",
        "var_y": "tipo_empleo.csv",
        "titulo": "Educación × Tipo de Empleo (CSV)",
        "descripcion": "Cruce 8×3 (Informal / Temporal / Formal, n = 50). Asociación positiva fuerte.",
        "badge": "CSV 8×3 (+)",
    },
    {
        "id": "csv_carga_estres",
        "tipo": "cruce_csv",
        "var_x": "carga_laboral.csv",
        "var_y": "nivel_estres.csv",
        "titulo": "Carga Laboral × Estrés (CSV Equipo)",
        "descripcion": "Cruce 3×3 (n = 50). Ideal para corroborar cálculo manual en pizarra.",
        "badge": "CSV 3×3 (+)",
    },
    {
        "id": "csv_carga_satis",
        "tipo": "cruce_csv",
        "var_x": "carga_laboral.csv",
        "var_y": "nivel_satisfaccion_laboral.csv",
        "titulo": "Carga Laboral × Satisfacción (CSV)",
        "descripcion": "Cruce 3×4 (n = 50). Demuestra una asociación NEGATIVA (inversa).",
        "badge": "CSV 3×4 (−)",
    },
    {
        "id": "kuklinski_west",
        "tipo": "matriz_fija",
        "titulo": "Kuklinski & West (1981) — Tabla 1",
        "descripcion": "Tabla clásica del informe (n = 542). Referencia bibliográfica estándar.",
        "nombre_x": "Expectativa Económica",
        "nombre_y": "Evaluación / Voto",
        "etiquetas_x": ["Mejor (1)", "Igual (2)", "Peor (3)"],
        "etiquetas_y": ["Mejor (1)", "Igual (2)", "Peor (3)"],
        "matriz": [[70, 85, 15], [10, 134, 41], [27, 60, 100]],
        "badge": "Literatura",
    },
    {
        "id": "comision1_ejemplo",
        "tipo": "matriz_fija",
        "titulo": "Ejemplo Comisión 1 (Sección 4.6)",
        "descripcion": "Nivel de Estudio vs. Rendimiento Académico (n = 60) del Marco Teórico.",
        "nombre_x": "Nivel de Estudio",
        "nombre_y": "Rendimiento Académico",
        "etiquetas_x": ["Bajo", "Medio", "Alto"],
        "etiquetas_y": ["Bajo", "Medio", "Alto"],
        "matriz": [[10, 5, 2], [4, 12, 6], [1, 5, 15]],
        "badge": "Comisión 1",
    },
    {
        "id": "caso_2x2_yule",
        "tipo": "matriz_fija",
        "titulo": "Caso Especial 2×2 (F27 y Q de Yule)",
        "descripcion": "Demuestra F27 (diferencia de proporciones en Somers) y F30 (γ = Q de Yule).",
        "nombre_x": "Asistencia a Clases",
        "nombre_y": "Resultado Final",
        "etiquetas_x": ["Baja", "Alta"],
        "etiquetas_y": ["Reprobado", "Aprobado"],
        "matriz": [[24, 8], [6, 42]],
        "badge": "2×2 · F27",
    },
    {
        "id": "independencia",
        "tipo": "matriz_fija",
        "titulo": "Independencia (Asociación Nula)",
        "descripcion": "Tabla 4 de primera_prueba.py (n = 270). Verifica F22, F43 y F52 (todo = 0).",
        "nombre_x": "Variable X",
        "nombre_y": "Variable Y",
        "etiquetas_x": ["Bajo", "Medio", "Alto"],
        "etiquetas_y": ["Bajo", "Medio", "Alto"],
        "matriz": [[30, 30, 30], [30, 30, 30], [30, 30, 30]],
        "badge": "Nula (= 0)",
    },
]

PROBLEMAS_COMISION_4 = [
    {
        "id": "problema_1",
        "numero": "Enunciado Práctico 1 (Datos Propios de Comisión 3)",
        "titulo": "Relación entre Carga Laboral y Nivel de Estrés",
        "contexto": (
            "A partir de la encuesta recolectada por la Comisión 3 a n = 50 trabajadores "
            "(carga_laboral.csv y nivel_estres.csv), se cruzaron la Carga Laboral (Baja < Media < Alta) "
            "y el Nivel de Estrés (Bajo < Medio < Alto), obteniéndose la tabla 3×3 adjunta."
        ),
        "consigna": (
            "Se pide a la Comisión 4: (a) Hallar n₀, C, D y los empates Tₓ, Tᵧ, Tₓᵧ (F7–F11); "
            "(b) Calcular γ, ε, τ_b, τ_a y d(Y·X) (F25–F35); (c) Determinar el EE e IC del 95% de γ "
            "y d(Y·X) (F57–F61) e interpretar la asociación y su significancia estadística."
        ),
        "caso_id": "csv_carga_estres",
        "nombre_x": "Carga Laboral",
        "nombre_y": "Nivel de Estrés",
        "etiquetas_x": ["Baja", "Media", "Alta"],
        "etiquetas_y": ["Bajo", "Medio", "Alto"],
        "matriz": [[8, 6, 1], [6, 6, 5], [1, 7, 10]],
    },
    {
        "id": "problema_2",
        "numero": "Enunciado Práctico 2 (Integración con Comisión 1)",
        "titulo": "Nivel de Estudio vs. Rendimiento Académico Universitario",
        "contexto": (
            "Retomando la tabla propuesta en el Marco Teórico de la Comisión 1 (Sección 4.6), "
            "se evaluó a n = 60 estudiantes según su Nivel de Estudio (X: Bajo, Medio, Alto) "
            "y su Rendimiento Académico (Y: Bajo, Medio, Alto)."
        ),
        "consigna": (
            "Se pide a la Comisión 4: (a) Verificar la partición F7 (n₀ = C + D + Tₓ + Tᵧ + Tₓᵧ); "
            "(b) Calcular las medidas ordinales y comprobar las identidades F36 (|γ| ≥ |τ_b|), "
            "F40 (d(Y·X)·d(X·Y) = τ_b²) y F53 (|ε| ≤ |d|); (c) Concluir sobre intensidad y significancia "
            "aclarando que asociación no implica causalidad."
        ),
        "caso_id": "comision1_ejemplo",
        "nombre_x": "Nivel de Estudio",
        "nombre_y": "Rendimiento Académico",
        "etiquetas_x": ["Bajo", "Medio", "Alto"],
        "etiquetas_y": ["Bajo", "Medio", "Alto"],
        "matriz": [[10, 5, 2], [4, 12, 6], [1, 5, 15]],
    },
]


def _cargar_css_local():
    """Lee static/css/styles.css para incrustarlo como respaldo a prueba de fallos MIME en Windows."""
    css_path = os.path.join(BASE_DIR, "static", "css", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


@app.after_request
def asegurar_headers_estaticos(response):
    """Fuerza encabezados MIME correctos y evita caché obsoleta."""
    if request.path.endswith(".css"):
        response.headers["Content-Type"] = "text/css; charset=utf-8"
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    elif request.path.endswith(".js"):
        response.headers["Content-Type"] = "application/javascript; charset=utf-8"
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


def _nombre_bonito(archivo):
    if archivo in NOMBRES_BONITOS:
        return NOMBRES_BONITOS[archivo]
    return os.path.splitext(archivo)[0].replace("_", " ").strip().title()


def _listar_variables_csv():
    variables = []
    if not os.path.isdir(CSV_DIR):
        return variables
    for fn in sorted(os.listdir(CSV_DIR)):
        if not fn.lower().endswith(".csv"):
            continue
        ruta = os.path.join(CSV_DIR, fn)
        try:
            df = cargar_variable(ruta)
            variables.append({
                "archivo": fn,
                "nombre": _nombre_bonito(fn),
                "filas": int(len(df)),
                "categorias": [str(c).strip().replace("_", " ") for c in df.columns.tolist()],
                "es_one_hot": es_csv_one_hot(df),
            })
        except Exception:
            continue
    return variables


def _detectar_delimitador(texto):
    muestra = "\n".join(texto.splitlines()[:10])
    try:
        return csv.Sniffer().sniff(muestra, delimiters=",;\t|").delimiter
    except Exception:
        return ";" if muestra.count(";") > muestra.count(",") else ","


def _parsear_csv_bytes(contenido_bytes):
    try:
        texto = contenido_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = contenido_bytes.decode("latin-1")
    delim = _detectar_delimitador(texto)
    df = pd.read_csv(io.StringIO(texto), sep=delim)
    df = df.dropna(how="all").dropna(axis=1, how="all")
    df.columns = [str(c).strip() for c in df.columns]
    return df


def _es_tabla_contingencia_directa(df):
    if df.shape[0] < 2 or df.shape[1] < 3:
        return False
    try:
        nums = df.iloc[:, 1:].apply(pd.to_numeric, errors="raise").to_numpy()
        if (nums < 0).any() or not ((nums % 1) == 0).all():
            return False
        if es_csv_one_hot(df):
            return False
        return True
    except Exception:
        return False


def _cruzar_desde_carpeta(archivo_x, archivo_y, titulo=None):
    ruta_x = os.path.join(CSV_DIR, os.path.basename(archivo_x))
    ruta_y = os.path.join(CSV_DIR, os.path.basename(archivo_y))
    if not os.path.exists(ruta_x) or not os.path.exists(ruta_y):
        raise FileNotFoundError("Uno de los archivos CSV no existe en archivo_csv/.")

    df_x = cargar_variable(ruta_x)
    df_y = cargar_variable(ruta_y)
    ct = construir_tabla_contingencia(df_x, df_y)

    nom_x = _nombre_bonito(os.path.basename(archivo_x))
    nom_y = _nombre_bonito(os.path.basename(archivo_y))
    res = resumen_tabla(
        ct.to_numpy(dtype=int),
        nombre=titulo or f"{nom_x} × {nom_y} (Cruce CSV)",
        etiquetas_x=[str(x) for x in ct.index.tolist()],
        etiquetas_y=[str(y) for y in ct.columns.tolist()],
        nombre_x=nom_x,
        nombre_y=nom_y,
    )
    res["fuente"] = f"{os.path.basename(archivo_x)} × {os.path.basename(archivo_y)}"
    return res


@app.route("/")
def index():
    variables = _listar_variables_csv()
    problemas_enriquecidos = []
    for p in PROBLEMAS_COMISION_4:
        sol = resumen_tabla(
            p["matriz"],
            nombre=p["titulo"],
            etiquetas_x=p["etiquetas_x"],
            etiquetas_y=p["etiquetas_y"],
            nombre_x=p["nombre_x"],
            nombre_y=p["nombre_y"],
        )
        problemas_enriquecidos.append({**p, "solucion": sol})

    return render_template(
        "index.html",
        variables=variables,
        casos=CASOS_RAPIDOS,
        problemas=problemas_enriquecidos,
        inline_css=_cargar_css_local(),
    )


@app.route("/api/cruzar-carpeta", methods=["POST"])
def api_cruzar_carpeta():
    try:
        data = request.get_json(force=True)
        var_x = data.get("var_x")
        var_y = data.get("var_y")
        if not var_x or not var_y:
            return jsonify({"error": "Debes elegir Variable X y Variable Y."}), 400
        if var_x == var_y:
            return jsonify({"error": "Selecciona dos variables diferentes (X ≠ Y)."}), 400
        return jsonify(_cruzar_desde_carpeta(var_x, var_y))
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/caso/<caso_id>", methods=["GET"])
def api_cargar_caso(caso_id):
    caso = next((c for c in CASOS_RAPIDOS if c["id"] == caso_id), None)
    if not caso:
        return jsonify({"error": "Caso no encontrado."}), 404
    try:
        if caso["tipo"] == "cruce_csv":
            res = _cruzar_desde_carpeta(caso["var_x"], caso["var_y"], titulo=caso["titulo"])
        else:
            res = resumen_tabla(
                caso["matriz"],
                nombre=caso["titulo"],
                etiquetas_x=caso["etiquetas_x"],
                etiquetas_y=caso["etiquetas_y"],
                nombre_x=caso["nombre_x"],
                nombre_y=caso["nombre_y"],
            )
            res["fuente"] = "Caso de prueba integrado"
        return jsonify(res)
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/calcular", methods=["POST"])
def api_calcular():
    try:
        data = request.get_json(force=True)
        matriz = data.get("matriz")
        if matriz is None:
            return jsonify({"error": "No se recibió la matriz de contingencia."}), 400

        matriz_int = []
        for fila in matriz:
            fila_limpia = []
            for val in fila:
                num = int(float(val)) if str(val).strip() != "" else 0
                if num < 0:
                    return jsonify({"error": "Las frecuencias no pueden ser negativas."}), 400
                fila_limpia.append(num)
            matriz_int.append(fila_limpia)

        res = resumen_tabla(
            matriz_int,
            nombre=data.get("nombre", "Tabla Ingresada Manualmente"),
            etiquetas_x=data.get("etiquetas_x"),
            etiquetas_y=data.get("etiquetas_y"),
            nombre_x=data.get("nombre_x", "Variable X (Filas)"),
            nombre_y=data.get("nombre_y", "Variable Y (Columnas)"),
        )
        res["fuente"] = "Ingreso manual del usuario"
        return jsonify(res)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error al calcular: {str(e)}"}), 500


@app.route("/api/inspeccionar-csv", methods=["POST"])
def api_inspeccionar_csv():
    try:
        archivo_x = request.files.get("archivo_variable1") or request.files.get("archivo")
        archivo_y = request.files.get("archivo_variable2") or request.files.get("archivo_y")

        if not archivo_x or not archivo_x.filename:
            return jsonify({"error": "Selecciona al menos un archivo .csv."}), 400

        df_x = _parsear_csv_bytes(archivo_x.read())
        if df_x.empty:
            return jsonify({"error": "El archivo CSV está vacío."}), 400

        if archivo_y and archivo_y.filename:
            df_y = _parsear_csv_bytes(archivo_y.read())
            if df_y.empty:
                return jsonify({"error": "El segundo archivo CSV está vacío."}), 400

            nom_x = _nombre_bonito(archivo_x.filename)
            nom_y = _nombre_bonito(archivo_y.filename)

            if es_csv_one_hot(df_x) and es_csv_one_hot(df_y):
                ct = cruzar_variables_one_hot(df_x, df_y)
                res = resumen_tabla(
                    ct.to_numpy(dtype=int),
                    nombre=f"Cruce CSV: {nom_x} × {nom_y}",
                    etiquetas_x=[str(x) for x in ct.index.tolist()],
                    etiquetas_y=[str(y) for y in ct.columns.tolist()],
                    nombre_x=nom_x,
                    nombre_y=nom_y,
                )
                res["fuente"] = f"{archivo_x.filename} × {archivo_y.filename} (One-Hot)"
                return jsonify({"modo": "matriz", "resultado": res})

            min_len = min(len(df_x), len(df_y))
            if min_len < 2:
                return jsonify({"error": "Los archivos deben tener al menos 2 registros."}), 400
            col_x_name = df_x.columns[-1] if len(df_x.columns) > 1 else df_x.columns[0]
            col_y_name = df_y.columns[-1] if len(df_y.columns) > 1 else df_y.columns[0]
            if col_x_name == col_y_name:
                col_x_name, col_y_name = nom_x, nom_y

            combinado = pd.DataFrame({
                col_x_name: df_x.iloc[:min_len, -1].astype(str).str.strip(),
                col_y_name: df_y.iloc[:min_len, -1].astype(str).str.strip(),
            })
            return jsonify({
                "modo": "registros",
                "archivo": f"{archivo_x.filename} + {archivo_y.filename}",
                "columnas": [col_x_name, col_y_name],
                "col_x": col_x_name,
                "col_y": col_y_name,
                "categorias": {
                    col_x_name: list(dict.fromkeys(combinado[col_x_name].dropna().tolist())),
                    col_y_name: list(dict.fromkeys(combinado[col_y_name].dropna().tolist())),
                },
                "total_registros": int(min_len),
                "datos_crudos": combinado.to_dict(orient="records"),
            })

        if es_csv_one_hot(df_x):
            return jsonify({
                "error": f"'{archivo_x.filename}' contiene una sola variable binaria (0/1). "
                         "Sube también un segundo archivo CSV en 'Variable 2 (Y)' para cruzarlos."
            }), 400

        if _es_tabla_contingencia_directa(df_x):
            etiquetas_x = [str(v).strip() for v in df_x.iloc[:, 0].tolist()]
            etiquetas_y = [str(c).strip() for c in df_x.columns[1:].tolist()]
            matriz = df_x.iloc[:, 1:].apply(pd.to_numeric).astype(int).to_numpy().tolist()

            esquina = str(df_x.columns[0]).strip()
            nombre_x, nombre_y = "Variable X (Filas)", "Variable Y (Columnas)"
            if "\\" in esquina or "/" in esquina:
                partes = esquina.replace("\\", "/").split("/", 1)
                nombre_x = partes[0].strip() or nombre_x
                nombre_y = partes[1].strip() or nombre_y

            res = resumen_tabla(
                matriz,
                nombre=f"CSV: {archivo_x.filename}",
                etiquetas_x=etiquetas_x,
                etiquetas_y=etiquetas_y,
                nombre_x=nombre_x,
                nombre_y=nombre_y,
            )
            res["fuente"] = archivo_x.filename
            return jsonify({"modo": "matriz", "resultado": res})

        if df_x.shape[1] < 2:
            return jsonify({
                "error": "El archivo tiene solo 1 columna. Sube un segundo archivo para Variable Y "
                         "o un CSV con al menos 2 columnas."
            }), 400

        columnas = list(df_x.columns)
        categorias = {
            col: list(dict.fromkeys(df_x[col].dropna().astype(str).str.strip().tolist()))
            for col in columnas
        }
        df_clean = df_x.fillna("").astype(str).apply(lambda c: c.str.strip())
        return jsonify({
            "modo": "registros",
            "archivo": archivo_x.filename,
            "columnas": columnas,
            "col_x": columnas[0],
            "col_y": columnas[1],
            "categorias": categorias,
            "total_registros": int(len(df_clean)),
            "datos_crudos": df_clean.to_dict(orient="records"),
        })

    except Exception as e:
        return jsonify({"error": f"No se pudo procesar el CSV: {str(e)}"}), 400


@app.route("/api/construir-desde-registros", methods=["POST"])
def api_construir_desde_registros():
    try:
        data = request.get_json(force=True)
        registros = data.get("datos_crudos", [])
        col_x = data.get("col_x")
        col_y = data.get("col_y")
        orden_x = data.get("orden_x")
        orden_y = data.get("orden_y")
        nombre = data.get("nombre", "Tabla desde CSV")

        if not registros or not col_x or not col_y:
            return jsonify({"error": "Faltan datos o columnas seleccionadas."}), 400

        df = pd.DataFrame(registros)
        df = df[(df[col_x] != "") & (df[col_y] != "")]
        ct = construir_tabla_contingencia(df[col_x], df[col_y], orden_x=orden_x, orden_y=orden_y)

        res = resumen_tabla(
            ct.to_numpy(dtype=int),
            nombre=nombre,
            etiquetas_x=[str(x) for x in ct.index.tolist()],
            etiquetas_y=[str(y) for y in ct.columns.tolist()],
            nombre_x=col_x,
            nombre_y=col_y,
        )
        res["fuente"] = nombre
        return jsonify(res)
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/exportar-csv", methods=["POST"])
def api_exportar_csv():
    data = request.get_json(force=True)
    matriz = data.get("matriz", [])
    etiquetas_x = data.get("etiquetas_x", [])
    etiquetas_y = data.get("etiquetas_y", [])
    nombre_x = data.get("nombre_x", "X")
    nombre_y = data.get("nombre_y", "Y")

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([f"{nombre_x} / {nombre_y}"] + etiquetas_y)
    for i, fila in enumerate(matriz):
        et = etiquetas_x[i] if i < len(etiquetas_x) else f"X{i+1}"
        writer.writerow([et] + fila)

    csv_bytes = ("\ufeff" + output.getvalue()).encode("utf-8")
    return Response(
        csv_bytes,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=tabla_contingencia_comision3.csv"},
    )


if __name__ == "__main__":
    print("=" * 68)
    print("  ESTADÍSTICA I (II-2026) — COMISIÓN 3: SOFTWARE Y DATOS (F1–F61)")
    print("  Medidas de Asociación para Variables con Escala Ordinal")
    print("  Abre en tu navegador: http://127.0.0.1:5000")
    print("=" * 68)
    app.run(debug=True, host="127.0.0.1", port=5000)
