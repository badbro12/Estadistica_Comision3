import numpy as np
import pandas as pd

# ============================================================
# FUNCIONES DE CÁLCULO
# ============================================================

def calcular_n0(n):
    """Total de pares posibles: n(n-1)/2"""
    return n * (n - 1) / 2

def contar_pares(tabla):
    """
    Calcula pares concordantes (C) y discordantes (D).
    Recorre todas las celdas y multiplica las que están
    abajo-derecha (C) o abajo-izquierda (D).
    """
    I, J = tabla.shape
    C, D = 0, 0
    for i in range(I):
        for j in range(J):
            for k in range(I):
                for l in range(J):
                    if i < k and j < l:
                        C += tabla[i, j] * tabla[k, l]
                    if i < k and j > l:
                        D += tabla[i, j] * tabla[k, l]
    return C, D

def calcular_empates(tabla):
    """
    Calcula T_xy (empates en ambas), T_x (solo en X),
    T_y (solo en Y) y la suma de cuadrados de las celdas.
    """
    # T_xy: misma celda
    T_xy = sum(nij * (nij - 1) / 2 for nij in tabla.flatten())
    # T_x: misma fila
    T_x = sum(fila * (fila - 1) / 2 for fila in tabla.sum(axis=1))
    # T_y: misma columna
    T_y = sum(col * (col - 1) / 2 for col in tabla.sum(axis=0))
    # Suma de cuadrados de las celdas
    sum_nij2 = np.sum(tabla ** 2)
    return T_xy, T_x, T_y, sum_nij2

def gamma(tabla):
    """Gamma de Goodman-Kruskal: (C - D) / (C + D)"""
    C, D = contar_pares(tabla)
    return (C - D) / (C + D) if (C + D) > 0 else np.nan

def epsilon(tabla):
    """Épsilon de Wilson: 2(C - D) / (n^2 - sum(n_ij^2))"""
    n = tabla.sum()
    C, D = contar_pares(tabla)
    _, _, _, sum_nij2 = calcular_empates(tabla)
    denom = n**2 - sum_nij2
    return (2 * (C - D)) / denom if denom > 0 else np.nan

def tau_b(tabla):
    """Tau-b de Kendall: (C - D) / sqrt((n0 - T_x)(n0 - T_y))"""
    n = tabla.sum()
    n0 = calcular_n0(n)
    C, D = contar_pares(tabla)
    _, T_x, T_y, _ = calcular_empates(tabla)
    denom = np.sqrt((n0 - T_x) * (n0 - T_y))
    return (C - D) / denom if denom > 0 else np.nan

def somers_d(tabla, direccion="Y"):
    """
    D de Somers.
    direccion="Y" → d(Y·X) = (C - D) / (n0 - T_x)
    direccion="X" → d(X·Y) = (C - D) / (n0 - T_y)
    """
    n = tabla.sum()
    n0 = calcular_n0(n)
    C, D = contar_pares(tabla)
    _, T_x, T_y, _ = calcular_empates(tabla)
    if direccion == "Y":
        denom = n0 - T_x
    else:
        denom = n0 - T_y
    return (C - D) / denom if denom > 0 else np.nan

def resumen_tabla(tabla, nombre="Tabla"):
    """
    Calcula TODAS las medidas para una tabla dada
    y devuelve un diccionario con los resultados.
    """
    n = tabla.sum()
    n0 = calcular_n0(n)
    C, D = contar_pares(tabla)
    T_xy, T_x, T_y, sum_nij2 = calcular_empates(tabla)

    resultados = {
        "nombre": nombre,
        "n": int(n),
        "n0": int(n0),
        "C": int(C),
        "D": int(D),
        "C_minus_D": int(C - D),
        "C_plus_D": int(C + D),
        "T_xy": int(T_xy),
        "T_x": int(T_x),
        "T_y": int(T_y),
        "sum_nij2": int(sum_nij2),
        "gamma": gamma(tabla),
        "epsilon": epsilon(tabla),
        "tau_b": tau_b(tabla),
        "somers_d_YX": somers_d(tabla, "Y"),
        "somers_d_XY": somers_d(tabla, "X"),
    }
    return resultados

def imprimir_resumen(resultados):
    """Imprime el resumen de una tabla de forma legible."""
    print("=" * 60)
    print(f"RESUMEN: {resultados['nombre']}")
    print("=" * 60)
    print(f"n  = {resultados['n']}")
    print(f"n0 = {resultados['n0']}")
    print(f"C  = {resultados['C']}")
    print(f"D  = {resultados['D']}")
    print(f"C - D = {resultados['C_minus_D']}")
    print(f"C + D = {resultados['C_plus_D']}")
    print(f"T_xy = {resultados['T_xy']}")
    print(f"T_x  = {resultados['T_x']}")
    print(f"T_y  = {resultados['T_y']}")
    print(f"Suma n_ij^2 = {resultados['sum_nij2']}")
    print("-" * 60)
    print(f"Gamma (γ)      = {resultados['gamma']:.4f}")
    print(f"Épsilon (ε)    = {resultados['epsilon']:.4f}")
    print(f"Tau-b (τ_b)    = {resultados['tau_b']:.4f}")
    print(f"Somers d(Y·X)  = {resultados['somers_d_YX']:.4f}")
    print(f"Somers d(X·Y)  = {resultados['somers_d_XY']:.4f}")
    print()

def mostrar_tabla(tabla, nombre_filas=None, nombre_columnas=None, titulo="Tabla"):
    """Muestra la tabla de contingencia con etiquetas (opcional)."""
    df = pd.DataFrame(tabla,
                      index=nombre_filas if nombre_filas else None,
                      columns=nombre_columnas if nombre_columnas else None)
    df["Total"] = df.sum(axis=1)
    df.loc["Total"] = df.sum()
    print(f"--- {titulo} ---")
    print(df)
    print()


# ============================================================
# DEFINIR TUS TABLAS (puedes poner tantas como quieras)
# ============================================================

tabla1 = np.array([
    [70,  85,  15],
    [10, 134,  41],
    [27,  60, 100]
])

tabla2 = np.array([
    [80, 15,  5],
    [10, 70, 20],
    [ 5, 15, 80]
])

tabla3 = np.array([
    [50, 30, 10],
    [20, 60, 25],
    [ 5, 40, 80]
])

tabla4 = np.array([
    [30, 30, 30],
    [30, 30, 30],
    [30, 30, 30]
])


# ============================================================
# EJECUTAR: solo llama a las funciones con cada tabla
# ============================================================

# Mostrar tablas
mostrar_tabla(tabla1, ["Mejor(1)", "Igual(2)", "Peor(3)"],
              ["Mejor(1)", "Igual(2)", "Peor(3)"],
              titulo="Tabla 1: Kuklinski y West (asociación fuerte positiva)")

mostrar_tabla(tabla2, ["Bajo", "Medio", "Alto"],
              ["Bajo", "Medio", "Alto"],
              titulo="Tabla 2: Simulación asociación fuerte")

mostrar_tabla(tabla3, ["Bajo", "Medio", "Alto"],
              ["Insatisfecho", "Neutral", "Satisfecho"],
              titulo="Tabla 3: Simulación asociación moderada")

mostrar_tabla(tabla4, ["A", "B", "C"],
              ["X", "Y", "Z"],
              titulo="Tabla 4: Independencia (asociación nula)")

# Calcular y mostrar resúmenes
for tabla, nombre in [
    (tabla1, "Tabla 1: Kuklinski y West"),
    (tabla2, "Tabla 2: Asociación fuerte"),
    (tabla3, "Tabla 3: Asociación moderada"),
    (tabla4, "Tabla 4: Independencia"),
]:
    resultados = resumen_tabla(tabla, nombre)
    imprimir_resumen(resultados)
    
    


#============================================================
# ESTA PARTE ES PARA CARFAR DATOS, AUN NO SE IMPLEMENTA, BORRAR SI QUEIRES CORRERLO
#============================================================
##Extra: Funciones para cargar datos desde archivos CSV
def cargar_variable(nombre_archivo, nombre_columna=None):
    """
    Carga un archivo .csv con los datos de una variable.
    Devuelve un DataFrame con columnas ['id', 'valor'].
    """
    df = pd.read_csv(nombre_archivo)
    
    # Si no se especifica el nombre de la columna, usa la última
    if nombre_columna is None:
        nombre_columna = df.columns[-1]
    
    # Verificar que exista la columna 'id' (o crear una si no existe)
    if 'id' not in df.columns:
        df['id'] = range(1, len(df) + 1)
    
    # Renombrar la columna de valores a 'valor'
    df = df.rename(columns={nombre_columna: 'valor'})
    df = df[['id', 'valor']]
    
    print(f"Cargado '{nombre_archivo}': {len(df)} registros, "
          f"{df['valor'].nunique()} categorías únicas")
    return df

def construir_tabla_contingencia(df_X, df_Y):
    """
    Cruza dos DataFrames (uno por variable) usando el 'id'
    y construye la tabla de contingencia.
    """
    # Unir por id
    df = pd.merge(df_X, df_Y, on='id', suffixes=('_X', '_Y'))
    
    if len(df) == 0:
        raise ValueError("⚠️ No hay IDs en común entre los dos archivos.")
    
    # Construir tabla de contingencia
    tabla = pd.crosstab(df['valor_X'], df['valor_Y'])
    
    # Ordenar categorías (si son ordinales, respetar el orden)
    # Opcional: puedes pasar el orden manualmente
    print(f"\nTabla de contingencia construida: {tabla.shape[0]}×{tabla.shape[1]}")
    print(f"   Total de personas: {len(df)}")
    return tabla, df

def tabla_a_numpy(tabla_df):
    """Convierte un DataFrame de tabla de contingencia a np.array."""
    return tabla_df.values

### 1. Cargar los dos archivos .csv
df_X = cargar_variable("variable_X.csv", nombre_columna="X")
df_Y = cargar_variable("variable_Y.csv", nombre_columna="Y")

# 2. Construir la tabla de contingencia
tabla_df, df_unido = construir_tabla_contingencia(df_X, df_Y)

# 3. Mostrar la tabla
print("\n--- Tabla de contingencia ---")
print(tabla_df)

# 4. Convertir a numpy y calcular medidas
tabla = tabla_a_numpy(tabla_df)
resultados = resumen_tabla(tabla, "Tabla desde CSV")
imprimir_resumen(resultados)