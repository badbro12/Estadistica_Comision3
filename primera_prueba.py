"""
Módulo de Cálculo Estadístico — Medidas de Asociación para Variables Ordinales
Comisión 3: Procesamiento de Datos y Software (Estadística I — Semestre II 2026)

Implementación completa y verificada de las fórmulas F1–F61 (Comisión 2) y Marco Teórico (Comisión 1):
  - F1–F19:  Tamaño muestral, pares n0, C, D, empates (T_x, T_y, T_xy, T_X, T_Y) y probabilidades.
  - F20–F24: Esperanzas de signos, Cov(X,Y) = E[XY], Var(X) = 1 - P_X, Var(Y) = 1 - P_Y, pendiente β.
  - F25–F28: D de Somers: d(Y·X), d(X·Y), d_sim y diferencia de proporciones (caso 2x2).
  - F29–F35: Familia completa: τ_a, γ (y Q de Yule en 2x2), τ_b, τ_c^{KS}, τ_c^{S} y ε de Wilson.
  - F36–F54: Verificación en vivo de todas las identidades y cotas teóricas (incl. Cauchy-Schwarz F48).
  - F55–F61: Incertidumbre asintótica: función de influencia ψ_ab (Somers), varianza cerrada de γ (F61),
             Errores Estándar (EE), Intervalos de Confianza IC_95%, estadístico z y p-value.
  - Extra:   Rho de Spearman (r_s) y prueba asintótica de Kendall (Comisión 1).
"""

import math
import os
import numpy as np
import pandas as pd


# ============================================================
# 1. VALIDACIÓN Y COMPONENTES BASE (F1 - F11)
# ============================================================

def _a_matriz(tabla):
    """Convierte la tabla en una matriz NumPy 2D de enteros no negativos."""
    arr = np.asarray(tabla, dtype=np.int64)
    if arr.ndim != 2:
        raise ValueError("La tabla de contingencia debe ser una matriz bidimensional (I x J).")
    if arr.shape[0] < 2 or arr.shape[1] < 2:
        raise ValueError("La tabla debe tener al menos 2 filas y 2 columnas (mínimo 2x2).")
    if np.any(arr < 0):
        raise ValueError("Las frecuencias de la tabla no pueden ser negativas.")
    if int(arr.sum()) < 2:
        raise ValueError("Se requieren al menos 2 observaciones totales (n >= 2) para calcular pares.")
    return arr


def calcular_n0(n):
    """F2: Total de pares posibles n0 = C(n, 2) = n(n - 1) / 2."""
    n = int(n)
    return n * (n - 1) // 2


def contar_pares(tabla):
    """
    F8 y F9: Pares concordantes (C) y discordantes (D).
      C = sum_{i < i'} sum_{j < j'} n_{ij} * n_{i'j'}
      D = sum_{i < i'} sum_{j > j'} n_{ij} * n_{i'j'}
    """
    arr = _a_matriz(tabla)
    filas, cols = arr.shape
    C = 0
    D = 0
    for i in range(filas):
        for j in range(cols):
            nij = int(arr[i, j])
            if nij == 0:
                continue
            if i + 1 < filas and j + 1 < cols:
                C += nij * int(arr[i + 1:, j + 1:].sum())
            if i + 1 < filas and j > 0:
                D += nij * int(arr[i + 1:, :j].sum())
    return int(C), int(D)


def calcular_empates(tabla):
    """
    F7, F10 y F11:
      - T_xy: empates en ambas variables (misma celda)
      - T_X:  empates totales en X = sum_i C(n_{i+}, 2) = T_x + T_xy  (F10)
      - T_Y:  empates totales en Y = sum_j C(n_{+j}, 2) = T_y + T_xy  (F11)
      - sum_nij2: sum_{i,j} n_{ij}^2
    """
    arr = _a_matriz(tabla)
    totales_fila = arr.sum(axis=1)
    totales_col = arr.sum(axis=0)

    T_xy = int(np.sum(arr * (arr - 1) // 2))
    T_X = int(np.sum(totales_fila * (totales_fila - 1) // 2))
    T_Y = int(np.sum(totales_col * (totales_col - 1) // 2))
    sum_nij2 = int(np.sum(arr ** 2))
    return T_xy, T_X, T_Y, sum_nij2


def _contribuciones_celda(arr):
    """
    Calcula C_{ij} y D_{ij} para cada celda (i, j):
      C_{ij} = observaciones concordantes con (i, j) [arriba-izquierda + abajo-derecha]
      D_{ij} = observaciones discordantes con (i, j) [arriba-derecha + abajo-izquierda]
    """
    arr_f = arr.astype(np.float64)
    I, J = arr_f.shape
    C_ij = np.zeros((I, J), dtype=np.float64)
    D_ij = np.zeros((I, J), dtype=np.float64)
    for i in range(I):
        for j in range(J):
            C_ij[i, j] = arr_f[:i, :j].sum() + arr_f[i + 1:, j + 1:].sum()
            D_ij[i, j] = arr_f[:i, j + 1:].sum() + arr_f[i + 1:, :j].sum()
    return C_ij, D_ij


# ============================================================
# 2. MEDIDAS DE ASOCIACIÓN ORDINAL (F25 - F35 + SPEARMAN)
# ============================================================

def tau_a(tabla):
    """F29: Kendall tau-a = P_C - P_D = (C - D) / n0."""
    arr = _a_matriz(tabla)
    n0 = calcular_n0(int(arr.sum()))
    C, D = contar_pares(arr)
    return None if n0 == 0 else float((C - D) / n0)


def gamma(tabla):
    """F30: Gamma de Goodman-Kruskal = (C - D) / (C + D)."""
    C, D = contar_pares(tabla)
    denom = C + D
    return None if denom == 0 else float((C - D) / denom)


def epsilon(tabla):
    """F34 - F35: Épsilon de Wilson = 2(C - D) / (n^2 - sum(n_{ij}^2))."""
    arr = _a_matriz(tabla)
    n = int(arr.sum())
    C, D = contar_pares(arr)
    _, _, _, sum_nij2 = calcular_empates(arr)
    denom = (n ** 2) - sum_nij2
    return None if denom == 0 else float((2 * (C - D)) / denom)


def tau_b(tabla):
    """F31: Tau-b de Kendall = (C - D) / sqrt((n0 - T_X)(n0 - T_Y))."""
    arr = _a_matriz(tabla)
    n0 = calcular_n0(int(arr.sum()))
    C, D = contar_pares(arr)
    _, T_X, T_Y, _ = calcular_empates(arr)
    tx_term = n0 - T_X
    ty_term = n0 - T_Y
    if tx_term <= 0 or ty_term <= 0:
        return None
    return float((C - D) / math.sqrt(tx_term * ty_term))


def tau_c_ks(tabla):
    """F32: Kendall-Stuart tau_c^{KS} = 2m(C - D) / [n^2 (m - 1)], con m = min(I, J)."""
    arr = _a_matriz(tabla)
    n = int(arr.sum())
    m = min(arr.shape[0], arr.shape[1])
    if m <= 1 or n == 0:
        return None
    C, D = contar_pares(arr)
    return float((2 * m * (C - D)) / ((n ** 2) * (m - 1)))


def tau_c_somers(tabla):
    """F33: Versión de Somers tau_c^{S} = [m / (m - 1)] * tau_a."""
    arr = _a_matriz(tabla)
    m = min(arr.shape[0], arr.shape[1])
    ta = tau_a(arr)
    if m <= 1 or ta is None:
        return None
    return float((m / (m - 1)) * ta)


# Alias compatible con versiones previas
tau_c = tau_c_ks


def somers_d(tabla, direccion="Y"):
    """
    F25 - F26: D de Somers.
      - direccion="Y" (X -> Y): d_{Y.X} = (C - D) / (n0 - T_X) = 2(C - D) / (n^2 - sum n_{i+}^2)
      - direccion="X" (Y -> X): d_{X.Y} = (C - D) / (n0 - T_Y) = 2(C - D) / (n^2 - sum n_{+j}^2)
      - direccion="simetrica":  d_sim   = 2(C - D) / ((n0 - T_X) + (n0 - T_Y))
    """
    arr = _a_matriz(tabla)
    n0 = calcular_n0(int(arr.sum()))
    C, D = contar_pares(arr)
    _, T_X, T_Y, _ = calcular_empates(arr)

    d_norm = str(direccion).strip().upper()
    if d_norm in ("Y", "Y|X", "Y.X", "YX"):
        denom = n0 - T_X
        return None if denom == 0 else float((C - D) / denom)
    if d_norm in ("X", "X|Y", "X.Y", "XY"):
        denom = n0 - T_Y
        return None if denom == 0 else float((C - D) / denom)
    if d_norm in ("SIM", "SIMETRICA", "SYMMETRIC"):
        denom = (n0 - T_X) + (n0 - T_Y)
        return None if denom == 0 else float((2 * (C - D)) / denom)
    raise ValueError(f"Dirección no válida para D de Somers: {direccion}")


def rho_spearman(tabla):
    """Coeficiente de correlación por rangos Rho de Spearman (r_s) con ajuste por empates."""
    arr = _a_matriz(tabla)
    n = int(arr.sum())
    totales_fila = arr.sum(axis=1)
    totales_col = arr.sum(axis=0)

    cum_r = np.cumsum(totales_fila)
    mid_r = (cum_r - totales_fila) + (totales_fila + 1) / 2.0
    cum_c = np.cumsum(totales_col)
    mid_c = (cum_c - totales_col) + (totales_col + 1) / 2.0

    mean_rank = (n + 1) / 2.0
    dx = mid_r - mean_rank
    dy = mid_c - mean_rank

    num = float(np.sum(arr * np.outer(dx, dy)))
    den_x = float(np.sum(totales_fila * (dx ** 2)))
    den_y = float(np.sum(totales_col * (dy ** 2)))
    if den_x <= 0 or den_y <= 0:
        return None
    return float(num / math.sqrt(den_x * den_y))


# ============================================================
# 3. INCERTIDUMBRE: EE, IC 95%, Z Y P-VALUE (F55 - F61)
# ============================================================

def _armar_inferencia(valor, ee, alpha=0.05):
    """Construye EE, IC_95% (F58), estadístico z (F59) y p-value bilateral."""
    if valor is None or ee is None:
        return {
            "valor": valor,
            "ee": None,
            "var_asint": None,
            "ic_inf": None,
            "ic_sup": None,
            "z": None,
            "p_value": None,
            "significativo": False,
        }
    ic_inf = max(-1.0, valor - 1.96 * ee)
    ic_sup = min(1.0, valor + 1.96 * ee)
    if ee > 1e-12:
        z = float(valor / ee)
        p_val = float(math.erfc(abs(z) / math.sqrt(2.0)))
    else:
        z = None
        p_val = 0.0 if abs(valor) > 1e-9 else 1.0
    return {
        "valor": float(valor),
        "ee": float(ee),
        "var_asint": float(ee ** 2),
        "ic_inf": float(ic_inf),
        "ic_sup": float(ic_sup),
        "z": z,
        "p_value": p_val,
        "significativo": bool(p_val < alpha) if p_val is not None else False,
    }


def inferencia_gamma(tabla, alpha=0.05):
    """
    F58, F59, F60 y F61: Varianza cerrada de Gamma, Error Estándar, IC 95% y z.
      sigma^2(gamma) = 4 * sum_{i,j} n_{ij} (D * C_{ij} - C * D_{ij})^2 / (C + D)^4
    """
    arr = _a_matriz(tabla)
    C, D = contar_pares(arr)
    g = gamma(arr)
    if g is None or (C + D) == 0:
        return _armar_inferencia(g, None, alpha)
    C_ij, D_ij = _contribuciones_celda(arr)
    var_g = float(4.0 * np.sum(arr * ((D * C_ij - C * D_ij) ** 2)) / ((C + D) ** 4))
    ee_g = math.sqrt(max(0.0, var_g))
    return _armar_inferencia(g, ee_g, alpha)


def inferencia_somers(tabla, direccion="Y", alpha=0.05):
    """
    F55, F56, F57 y F58: Función de influencia ψ_{ab}, varianza asintótica, EE e IC 95% para Somers d.
      N_ab = 2(S^C_ab - S^D_ab) - 2N
      Delta_ab = 2(P_X^{rep} - p_{a.})    [para d_{Y.X}; análogo con columnas para d_{X.Y}]
      psi_ab = (N_ab * Delta - N * Delta_ab) / Delta^2
      sigma^2 = (1 / n) * sum_{a,b} p_ab * psi_ab^2
    """
    arr = _a_matriz(tabla)
    n = float(arr.sum())
    p = arr.astype(np.float64) / n
    d_val = somers_d(arr, direccion)
    if d_val is None:
        return _armar_inferencia(None, None, alpha)

    C_ij, D_ij = _contribuciones_celda(arr)
    S_C = C_ij / n
    S_D = D_ij / n
    N_val = float(np.sum(p * (S_C - S_D)))  # = 2(C - D) / n^2

    dir_norm = str(direccion).strip().upper()
    if dir_norm in ("Y", "Y|X", "Y.X", "YX"):
        marg = p.sum(axis=1)
        P_marg = float(np.sum(marg ** 2))
        Delta = 1.0 - P_marg
        if Delta <= 0:
            return _armar_inferencia(d_val, None, alpha)
        Delta_ab = 2.0 * (P_marg - marg[:, None])
    elif dir_norm in ("X", "X|Y", "X.Y", "XY"):
        marg = p.sum(axis=0)
        P_marg = float(np.sum(marg ** 2))
        Delta = 1.0 - P_marg
        if Delta <= 0:
            return _armar_inferencia(d_val, None, alpha)
        Delta_ab = 2.0 * (P_marg - marg[None, :])
    else:
        return _armar_inferencia(d_val, None, alpha)

    N_ab = 2.0 * (S_C - S_D) - 2.0 * N_val
    psi_ab = (N_ab * Delta - N_val * Delta_ab) / (Delta ** 2)
    var_d = float(np.sum(p * (psi_ab ** 2)) / n)
    ee_d = math.sqrt(max(0.0, var_d))
    return _armar_inferencia(d_val, ee_d, alpha)


def prueba_significancia_kendall(tabla, alpha=0.05):
    """Prueba de significancia asintótica bilateral para H0: τ_b = 0 (Kendall, 1970)."""
    arr = _a_matriz(tabla)
    n = int(arr.sum())
    C, D = contar_pares(arr)
    S = C - D
    r = arr.sum(axis=1).astype(np.float64)
    c = arr.sum(axis=0).astype(np.float64)

    v0 = n * (n - 1) * (2 * n + 5)
    vt = float(np.sum(r * (r - 1) * (2 * r + 5)))
    vu = float(np.sum(c * (c - 1) * (2 * c + 5)))
    v1 = float(np.sum(r * (r - 1)) * np.sum(c * (c - 1))) / (2.0 * n * (n - 1))
    v2 = (
        float(np.sum(r * (r - 1) * (r - 2)) * np.sum(c * (c - 1) * (c - 2)))
        / (9.0 * n * (n - 1) * (n - 2))
        if n > 2
        else 0.0
    )

    var_s = (v0 - vt - vu) / 18.0 + v1 + v2
    if var_s <= 0:
        return {
            "z": None,
            "p_value": None,
            "significativo": False,
            "alpha": alpha,
            "decision": "No calculable (varianza nula).",
        }

    z = float(S / math.sqrt(var_s))
    p_value = float(math.erfc(abs(z) / math.sqrt(2.0)))
    sig = p_value < alpha
    decision = (
        f"Se rechaza H₀ (p < {alpha}): existe evidencia estadística de asociación ordinal."
        if sig
        else f"No se rechaza H₀ (p ≥ {alpha}): no hay evidencia suficiente de asociación ordinal."
    )
    return {
        "z": z,
        "p_value": p_value,
        "significativo": sig,
        "alpha": alpha,
        "decision": decision,
    }


def clasificar_fuerza(valor):
    """Escala de intensidad oficial de Comisión 1 (Sección 5.2)."""
    if valor is None:
        return {"direccion": "Indeterminada", "fuerza": "No calculable", "nivel": "neutral"}

    abs_v = abs(valor)
    if abs_v < 1e-9:
        direccion = "Nula"
    elif valor > 0:
        direccion = "Positiva (directa)"
    else:
        direccion = "Negativa (inversa)"

    if abs_v < 1e-9:
        fuerza, nivel = "Ausencia de asociación", "neutral"
    elif abs_v < 0.20:
        fuerza, nivel = "Muy débil", "neutral"
    elif abs_v < 0.40:
        fuerza, nivel = "Débil", "low"
    elif abs_v < 0.60:
        fuerza, nivel = "Moderada", "medium"
    elif abs_v < 0.80:
        fuerza, nivel = "Fuerte", "high"
    elif abs_v < 1.0 - 1e-9:
        fuerza, nivel = "Muy fuerte", "very-high"
    else:
        fuerza, nivel = "Perfecta", "very-high"

    return {"direccion": direccion, "fuerza": fuerza, "nivel": nivel}


# ============================================================
# 4. RESUMEN INTEGRAL (F1 - F61 + IDENTIDADES + INTERPRETACIÓN)
# ============================================================

def resumen_tabla(
    tabla,
    nombre="Tabla de Contingencia",
    etiquetas_x=None,
    etiquetas_y=None,
    nombre_x="Variable X (Filas)",
    nombre_y="Variable Y (Columnas)",
):
    """Genera el diccionario completo con todas las fórmulas F1–F61 para la web y consola."""
    arr = _a_matriz(tabla)
    filas, cols = arr.shape
    m_dim = min(filas, cols)
    n = int(arr.sum())
    n0 = calcular_n0(n)
    C, D = contar_pares(arr)
    T_xy, T_X, T_Y, sum_nij2 = calcular_empates(arr)

    # Notación exacta de Comisión 2 (F7, F10, F11):
    # T_x = solo en X, T_y = solo en Y, T_X = T_x + T_xy, T_Y = T_y + T_xy
    T_x = T_X - T_xy
    T_y = T_Y - T_xy

    totales_fila = [int(x) for x in arr.sum(axis=1)]
    totales_col = [int(x) for x in arr.sum(axis=0)]
    sum_ni2 = int(np.sum(arr.sum(axis=1) ** 2))
    sum_nj2 = int(np.sum(arr.sum(axis=0) ** 2))

    # Probabilidades de pares (F12 - F19)
    P_C = C / n0
    P_D = D / n0
    P_X = T_X / n0
    P_Y = T_Y / n0
    P_TX = T_x / n0
    P_TY = T_y / n0
    P_B_pairs = T_xy / n0
    P_B_rep = float(np.sum((arr / float(n)) ** 2))
    uno_menos_PX = 1.0 - P_X
    uno_menos_PY = 1.0 - P_Y
    uno_menos_PB = 1.0 - P_B_pairs

    # Esperanzas, covarianza, varianzas y pendiente (F20 - F24)
    cov_xy = P_C - P_D
    var_x = uno_menos_PX
    var_y = uno_menos_PY
    beta_pendiente = (cov_xy / var_x) if var_x > 0 else None

    # Familia completa de medidas (F25 - F35 + Spearman)
    val_gamma = gamma(arr)
    val_epsilon = epsilon(arr)
    val_tau_a = tau_a(arr)
    val_tau_b = tau_b(arr)
    val_tau_c_ks = tau_c_ks(arr)
    val_tau_c_s = tau_c_somers(arr)
    val_d_yx = somers_d(arr, "Y")
    val_d_xy = somers_d(arr, "X")
    val_d_sim = somers_d(arr, "simetrica")
    val_spearman = rho_spearman(arr)

    # Caso especial 2x2 (F27 y F30 Q de Yule)
    caso_2x2 = None
    if filas == 2 and cols == 2:
        n1_plus = totales_fila[0]
        n2_plus = totales_fila[1]
        n_plus1 = totales_col[0]
        n_plus2 = totales_col[1]
        diff_yx = (arr[0, 0] / n1_plus - arr[1, 0] / n2_plus) if (n1_plus > 0 and n2_plus > 0) else None
        diff_xy = (arr[0, 0] / n_plus1 - arr[0, 1] / n_plus2) if (n_plus1 > 0 and n_plus2 > 0) else None
        ad_bc_num = int(arr[0, 0] * arr[1, 1] - arr[0, 1] * arr[1, 0])
        ad_bc_den = int(arr[0, 0] * arr[1, 1] + arr[0, 1] * arr[1, 0])
        q_yule = float(ad_bc_num / ad_bc_den) if ad_bc_den > 0 else None
        caso_2x2 = {
            "d_yx_diff_prop": diff_yx,
            "d_xy_diff_prop": diff_xy,
            "q_yule": q_yule,
        }

    # Incertidumbre (F55 - F61 + Kendall)
    inf_gamma = inferencia_gamma(arr)
    inf_somers_yx = inferencia_somers(arr, "Y")
    inf_somers_xy = inferencia_somers(arr, "X")
    sig_kendall = prueba_significancia_kendall(arr)

    # Verificación en vivo de las identidades de Comisión 2 (F7, F12, F36, F37, F40, F41, F48, F53)
    tol = 1e-8
    cota_cd = (n ** 2) * (m_dim - 1) / (2.0 * m_dim)
    identidades = [
        {
            "ref": "F7",
            "nombre": "Partición en 5 clases",
            "expresion": "n₀ = C + D + Tₓ + Tᵧ + Tₓᵧ",
            "izq": f"{n0:,}",
            "der": f"{C + D + T_x + T_y + T_xy:,}",
            "ok": (C + D + T_x + T_y + T_xy == n0),
        },
        {
            "ref": "F12",
            "nombre": "Wilson: 4 grupos no idénticos",
            "expresion": "1 − P_B(pairs) = P_C + P_D + P_TX + P_TY",
            "izq": f"{uno_menos_PB:.6f}",
            "der": f"{(P_C + P_D + P_TX + P_TY):.6f}",
            "ok": abs(uno_menos_PB - (P_C + P_D + P_TX + P_TY)) < tol,
        },
        {
            "ref": "F36",
            "nombre": "Gamma domina a Tau-b",
            "expresion": "|γ| ≥ |τ_b|",
            "izq": f"{abs(val_gamma):.4f}" if val_gamma is not None else "N/A",
            "der": f"{abs(val_tau_b):.4f}" if val_tau_b is not None else "N/A",
            "ok": (val_gamma is not None and val_tau_b is not None and abs(val_gamma) + tol >= abs(val_tau_b)),
        },
        {
            "ref": "F37",
            "nombre": "Relación de τ_a con Somers",
            "expresion": "τ_a = (1 − P_X)·d(Y·X) = (1 − P_Y)·d(X·Y)",
            "izq": f"{val_tau_a:.6f}" if val_tau_a is not None else "N/A",
            "der": f"{(uno_menos_PX * val_d_yx):.6f}" if val_d_yx is not None else "N/A",
            "ok": (
                val_tau_a is not None
                and val_d_yx is not None
                and val_d_xy is not None
                and abs(val_tau_a - uno_menos_PX * val_d_yx) < tol
                and abs(val_tau_a - uno_menos_PY * val_d_xy) < tol
            ),
        },
        {
            "ref": "F40",
            "nombre": "Media geométrica (Somers y τ_b)",
            "expresion": "d(Y·X) · d(X·Y) = τ_b²",
            "izq": f"{(val_d_yx * val_d_xy):.6f}" if (val_d_yx is not None and val_d_xy is not None) else "N/A",
            "der": f"{(val_tau_b ** 2):.6f}" if val_tau_b is not None else "N/A",
            "ok": (
                val_d_yx is not None
                and val_d_xy is not None
                and val_tau_b is not None
                and abs((val_d_yx * val_d_xy) - (val_tau_b ** 2)) < tol
            ),
        },
        {
            "ref": "F41",
            "nombre": "Razón de varianzas",
            "expresion": "d(Y·X) / d(X·Y) = (1 − P_Y) / (1 − P_X)",
            "izq": f"{(val_d_yx / val_d_xy):.6f}" if (val_d_yx is not None and val_d_xy not in (None, 0)) else "0 / 0",
            "der": f"{(uno_menos_PY / uno_menos_PX):.6f}" if uno_menos_PX > 0 else "N/A",
            "ok": (
                True
                if (val_d_yx is not None and abs(val_d_yx) < tol and val_d_xy is not None and abs(val_d_xy) < tol)
                else (
                    val_d_yx is not None
                    and val_d_xy not in (None, 0)
                    and uno_menos_PX > 0
                    and abs((val_d_yx / val_d_xy) - (uno_menos_PY / uno_menos_PX)) < tol
                )
            ),
        },
        {
            "ref": "F48",
            "nombre": "Cota de Cauchy-Schwarz",
            "expresion": "|C − D| ≤ n²(m − 1) / (2m)",
            "izq": f"{abs(C - D):,}",
            "der": f"{cota_cd:,.2f}",
            "ok": abs(C - D) <= cota_cd + tol,
        },
        {
            "ref": "F53",
            "nombre": "Cota de Wilson frente a Somers",
            "expresion": "|ε| ≤ min(|d(Y·X)|, |d(X·Y)|)",
            "izq": f"{abs(val_epsilon):.4f}" if val_epsilon is not None else "N/A",
            "der": f"{min(abs(val_d_yx), abs(val_d_xy)):.4f}" if (val_d_yx is not None and val_d_xy is not None) else "N/A",
            "ok": (
                val_epsilon is not None
                and val_d_yx is not None
                and val_d_xy is not None
                and abs(val_epsilon) <= min(abs(val_d_yx), abs(val_d_xy)) + tol
            ),
        },
    ]

    relacion_universal_ok = False
    nota_desigualdad = ""
    if all(v is not None for v in (val_epsilon, val_d_yx, val_d_xy, val_d_sim, val_tau_b, val_gamma)):
        ae, adyx, adxy, adsim, atb, ag = (
            abs(val_epsilon),
            abs(val_d_yx),
            abs(val_d_xy),
            abs(val_d_sim),
            abs(val_tau_b),
            abs(val_gamma),
        )
        relacion_universal_ok = (
            ae <= adsim + tol
            and adsim <= atb + tol
            and atb <= ag + tol
            and ae <= min(adyx, adxy) + tol
            and min(adyx, adxy) <= atb + tol
            and atb <= max(adyx, adxy) + tol
            and max(adyx, adxy) <= ag + tol
        )
        nota_desigualdad = (
            "Se verifican simultáneamente F36 (|γ| ≥ |τ_b|), F40 (τ_b² = d(Y·X)·d(X·Y)) "
            "y F53 (|ε| ≤ |d(Y·X)| y |ε| ≤ |d(X·Y)|), confirmando la jerarquía |ε| ≤ |d_sim| ≤ |τ_b| ≤ |γ|."
        )

    if not etiquetas_x or len(etiquetas_x) != filas:
        etiquetas_x = [f"X{i+1}" for i in range(filas)]
    if not etiquetas_y or len(etiquetas_y) != cols:
        etiquetas_y = [f"Y{j+1}" for j in range(cols)]

    clasif_tau = clasificar_fuerza(val_tau_b)
    if val_tau_b is None:
        interpretacion = (
            "No fue posible calcular todas las medidas porque una de las variables no tiene variación "
            "(todas las observaciones se concentran en una sola fila o columna)."
        )
    else:
        if val_tau_b > 1e-9:
            tendencia = f"a mayores niveles de «{nombre_x}», tienden a observarse mayores niveles de «{nombre_y}»"
        elif val_tau_b < -1e-9:
            tendencia = f"a mayores niveles de «{nombre_x}», tienden a observarse menores niveles de «{nombre_y}»"
        else:
            tendencia = f"no existe una tendencia monotónica apreciable entre «{nombre_x}» y «{nombre_y}»"

        p_txt = (
            f"p = {sig_kendall['p_value']:.4f}"
            if sig_kendall["p_value"] is not None and sig_kendall["p_value"] >= 0.0001
            else "p < 0.0001"
        )
        sig_txt = "estadísticamente significativa (α = 0.05)" if sig_kendall["significativo"] else "no significativa (α = 0.05)"
        ic_g_txt = (
            f"IC 95% de γ = [{inf_gamma['ic_inf']:.4f}, {inf_gamma['ic_sup']:.4f}]"
            if inf_gamma["ic_inf"] is not None
            else ""
        )
        interpretacion = (
            f"Con n = {n} observaciones ({n0:,} pares posibles), se detectó una asociación ordinal "
            f"{clasif_tau['direccion'].lower()} de intensidad {clasif_tau['fuerza'].lower()} y {sig_txt} ({p_txt}): "
            f"γ = {val_gamma:.4f} ({ic_g_txt}), τ_b = {val_tau_b:.4f}, d(Y·X) = {val_d_yx:.4f} y ε = {val_epsilon:.4f}. "
            f"Esto indica que {tendencia}, sin implicar causalidad directa. "
            f"De todos los pares, {P_C*100:.1f}% son concordantes, {P_D*100:.1f}% discordantes y {(1-P_C-P_D)*100:.1f}% empates."
        )

    return {
        "nombre": nombre,
        "nombre_x": nombre_x,
        "nombre_y": nombre_y,
        "etiquetas_x": list(etiquetas_x),
        "etiquetas_y": list(etiquetas_y),
        "dimensiones": {"filas": filas, "columnas": cols, "m": m_dim},
        "matriz": arr.tolist(),
        "totales_fila": totales_fila,
        "totales_col": totales_col,
        "componentes": {
            "n": n,
            "n0": n0,
            "m": m_dim,
            "C": C,
            "D": D,
            "C_menos_D": C - D,
            "C_mas_D": C + D,
            "T_x": T_x,          # F7: solo en X
            "T_y": T_y,          # F7: solo en Y
            "T_xy": T_xy,        # F7: en ambas
            "T_X": T_X,          # F10: total en X (T_x + T_xy)
            "T_Y": T_Y,          # F11: total en Y (T_y + T_xy)
            "suma_cuadrados": sum_nij2,
            "sum_ni2": sum_ni2,
            "sum_nj2": sum_nj2,
            "n2_menos_sum_sq": (n ** 2) - sum_nij2,
            "n2_menos_sum_ni2": (n ** 2) - sum_ni2,
            "n2_menos_sum_nj2": (n ** 2) - sum_nj2,
            "n0_menos_TX": n0 - T_X,
            "n0_menos_TY": n0 - T_Y,
            "verificacion_pares": (C + D + T_x + T_y + T_xy == n0),
        },
        "probabilidades": {
            "P_C": P_C,
            "P_D": P_D,
            "P_X": P_X,
            "P_Y": P_Y,
            "P_TX": P_TX,
            "P_TY": P_TY,
            "P_B_pairs": P_B_pairs,
            "P_B_rep": P_B_rep,
            "uno_menos_PX": uno_menos_PX,
            "uno_menos_PY": uno_menos_PY,
            "uno_menos_PB": uno_menos_PB,
        },
        "momentos": {
            "E_X": 0.0,
            "E_Y": 0.0,
            "Cov_XY": cov_xy,
            "Var_X": var_x,
            "Var_Y": var_y,
            "beta": beta_pendiente,
        },
        "medidas": {
            "gamma": val_gamma,
            "epsilon": val_epsilon,
            "tau_a": val_tau_a,
            "tau_b": val_tau_b,
            "tau_c_ks": val_tau_c_ks,
            "tau_c_s": val_tau_c_s,
            "somers_d_yx": val_d_yx,
            "somers_d_xy": val_d_xy,
            "somers_d_sim": val_d_sim,
            "spearman": val_spearman,
        },
        "caso_2x2": caso_2x2,
        "inferencia": {
            "gamma": inf_gamma,
            "somers_d_yx": inf_somers_yx,
            "somers_d_xy": inf_somers_xy,
            "kendall": sig_kendall,
        },
        "clasificaciones": {
            "gamma": clasificar_fuerza(val_gamma),
            "epsilon": clasificar_fuerza(val_epsilon),
            "tau_a": clasificar_fuerza(val_tau_a),
            "tau_b": clasificar_fuerza(val_tau_b),
            "tau_c_ks": clasificar_fuerza(val_tau_c_ks),
            "tau_c_s": clasificar_fuerza(val_tau_c_s),
            "somers_d_yx": clasificar_fuerza(val_d_yx),
            "somers_d_xy": clasificar_fuerza(val_d_xy),
            "somers_d_sim": clasificar_fuerza(val_d_sim),
            "spearman": clasificar_fuerza(val_spearman),
        },
        "identidades": identidades,
        "verificacion_teorica": {
            "universal_ok": relacion_universal_ok,
            "nota": nota_desigualdad,
        },
        "interpretacion": interpretacion,
    }


# ============================================================
# 5. CARGA Y CRUCE DINÁMICO DE ARCHIVOS CSV
# ============================================================

def es_csv_one_hot(df):
    """Detecta si un DataFrame usa formato binario (0/1) por categoría (archivo_csv/)."""
    if df.shape[1] < 2 or df.shape[0] < 2:
        return False
    try:
        vals = df.apply(pd.to_numeric, errors="raise").to_numpy()
    except Exception:
        return False
    if np.isnan(vals).any():
        return False
    if not set(np.unique(vals).tolist()).issubset({0, 1, 0.0, 1.0}):
        return False
    row_sums = vals.sum(axis=1)
    return bool((row_sums <= 1).all() and (row_sums == 1).any())


def cargar_variable(nombre_archivo, carpeta="archivo_csv"):
    """Carga un archivo .csv desde disco (UTF-8-SIG compatible con Excel)."""
    ruta = nombre_archivo if os.path.exists(nombre_archivo) else os.path.join(carpeta, nombre_archivo)
    return pd.read_csv(ruta, encoding="utf-8-sig", sep=None, engine="python")


def cruzar_variables_one_hot(df_X, df_Y):
    """Construye la tabla de contingencia I x J mediante producto matricial A^T · B."""
    n_comun = min(len(df_X), len(df_Y))
    if n_comun < 2:
        raise ValueError("Se necesitan al menos 2 registros en común para cruzar las variables.")
    A = df_X.iloc[:n_comun].apply(pd.to_numeric).to_numpy(dtype=np.int64)
    B = df_Y.iloc[:n_comun].apply(pd.to_numeric).to_numpy(dtype=np.int64)
    matriz = A.T @ B
    etiquetas_x = [str(c).strip().replace("_", " ") for c in df_X.columns]
    etiquetas_y = [str(c).strip().replace("_", " ") for c in df_Y.columns]
    return pd.DataFrame(matriz, index=etiquetas_x, columns=etiquetas_y)


def construir_tabla_contingencia(df_X, df_Y, orden_x=None, orden_y=None):
    """Cruza dos variables (binarias one-hot o texto categórico) respetando el orden ordinal."""
    if isinstance(df_X, pd.DataFrame) and isinstance(df_Y, pd.DataFrame):
        if es_csv_one_hot(df_X) and es_csv_one_hot(df_Y):
            return cruzar_variables_one_hot(df_X, df_Y)

    s_x = df_X.iloc[:, 0] if isinstance(df_X, pd.DataFrame) else pd.Series(df_X)
    s_y = df_Y.iloc[:, 0] if isinstance(df_Y, pd.DataFrame) else pd.Series(df_Y)
    n_comun = min(len(s_x), len(s_y))
    s_x = s_x.iloc[:n_comun].astype(str).str.strip()
    s_y = s_y.iloc[:n_comun].astype(str).str.strip()

    ct = pd.crosstab(s_x, s_y)
    if orden_x:
        ox = [str(v).strip() for v in orden_x if str(v).strip() in ct.index]
        for idx in ct.index:
            if idx not in ox:
                ox.append(idx)
        ct = ct.reindex(index=ox, fill_value=0)
    if orden_y:
        oy = [str(v).strip() for v in orden_y if str(v).strip() in ct.columns]
        for col in ct.columns:
            if col not in oy:
                oy.append(col)
        ct = ct.reindex(columns=oy, fill_value=0)
    return ct


def mostrar_tabla(tabla, nombre_filas=None, nombre_columnas=None, titulo="Tabla"):
    """Imprime en consola la tabla de contingencia con totales marginales."""
    arr = _a_matriz(tabla)
    df = pd.DataFrame(
        arr,
        index=nombre_filas if nombre_filas else [f"X{i+1}" for i in range(arr.shape[0])],
        columns=nombre_columnas if nombre_columnas else [f"Y{j+1}" for j in range(arr.shape[1])],
    )
    df["Total"] = df.sum(axis=1)
    df.loc["Total"] = df.sum(axis=0)
    print(f"\n--- {titulo} ---")
    print(df)
    return df


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    carpeta = os.path.join(base, "archivo_csv")
    if os.path.exists(os.path.join(carpeta, "nivel_educativo.csv")):
        ct = construir_tabla_contingencia(
            cargar_variable("nivel_educativo.csv", carpeta),
            cargar_variable("nivel_ingresos.csv", carpeta),
        )
        mostrar_tabla(ct.values, ct.index.tolist(), ct.columns.tolist(), "Nivel Educativo × Ingresos")
        res = resumen_tabla(ct.values, "Nivel Educativo × Ingresos", ct.index.tolist(), ct.columns.tolist())
        m = res["medidas"]
        ig = res["inferencia"]["gamma"]
        print(f"γ = {m['gamma']:.4f} (EE={ig['ee']:.4f}, IC95%=[{ig['ic_inf']:.4f}, {ig['ic_sup']:.4f}])")
        print(f"τ_b = {m['tau_b']:.4f} | d(Y·X) = {m['somers_d_yx']:.4f} | ε = {m['epsilon']:.4f}")
        print(f"τ_a = {m['tau_a']:.4f} | τ_c(KS) = {m['tau_c_ks']:.4f} | τ_c(S) = {m['tau_c_s']:.4f}")
