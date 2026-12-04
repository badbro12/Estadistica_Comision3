# Estadistica_Comision3 — Medidas de Asociación Ordinal (F1–F61)

Aplicación web profesional desarrollada en **Python + Flask + NumPy + Pandas + Chart.js** para la **Comisión 3 (Procesamiento de Datos y Software)** de **Estadística I (Semestre II 2026)**.

## Cobertura Completa
- **Comisión 1 (Marco Teórico):** Escala de intensidad (Sec. 5.2), Rho de Spearman, tabla ejemplo Sec. 4.6 y prueba de significancia (α = 0.05).
- **Comisión 2 (Fórmulas F1–F61):**
  - Componentes y probabilidades de pares (`F1–F19`).
  - Enfoque de signos, Esperanzas, Covarianza, Varianzas y pendiente β (`F20–F24`).
  - Familia completa: `d(Y·X)`, `d(X·Y)`, `d_sim`, `τ_a`, `γ` (y `Q de Yule` / `F27` en 2×2), `τ_b`, `τ_c^{KS}`, `τ_c^{S}` y `ε` de Wilson (`F25–F35`).
  - Verificación automática en vivo de identidades (`F7, F12, F36, F37, F40, F41, F48, F53`).
  - Incertidumbre asintótica: función de influencia `ψ_ab` para Somers (`F56–F58`) y varianza cerrada para Gamma (`F58–F61`), con `EE`, `IC 95%`, `z` y `p-value`.
- **Comisión 3 (Software y Datos):** Editor manual interactivo (para llenar cualquier valor y tamaño), cruce dinámico de archivos `.csv` (`Aᵀ · B`), carga de 1 o 2 CSV nuevos, casos de prueba y gráficos interactivos.
- **Comisión 4 (Enunciados Prácticos):** 2 ejercicios listos para proyectar con clave ocultable.

## Ejecución rápida (Windows / VS Code)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Abre en tu navegador: **http://127.0.0.1:5000**
