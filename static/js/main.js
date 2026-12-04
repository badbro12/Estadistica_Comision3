/* =========================================================
   Comisión 3 — Interfaz Gráfica Interactiva (F1–F61 Completas)
   ========================================================= */

let state = {
  nombre: "",
  fuente: "",
  nombre_x: "",
  nombre_y: "",
  etiquetas_x: [],
  etiquetas_y: [],
  matriz: [],
  resultado: null,
  somersMode: "yx",
  heatmapMode: "freq",
  csvRawPayload: null,
  orderX: [],
  orderY: [],
};

let measuresChart = null;
let pairsChart = null;
let calcDebounce = null;

const fmt = (v) => (v === null || v === undefined ? "N/A" : Number(v).toFixed(4));
const fmtSigned = (v) => (v === null || v === undefined ? "N/A" : (v > 0 ? "+" : "") + Number(v).toFixed(4));
const fmtInt = (v) => Number(v).toLocaleString("es-BO");
const fmtP = (p) => (p === null || p === undefined ? "N/A" : p < 0.0001 ? "< 0.0001" : Number(p).toFixed(4));

function showAlert(msg) {
  const el = document.getElementById("alertBox");
  el.textContent = "⚠️ " + msg;
  el.classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
  setTimeout(() => el.classList.add("hidden"), 8000);
}

function hideAlert() {
  document.getElementById("alertBox").classList.add("hidden");
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initTheme();
  initEditorControls();
  initCrossFolderCsv();
  initCasosRapidos();
  initDualUpload();
  initSomersSwitch();
  initHeatmapControls();
  initExportAndPrint();
  initProblemsSection();

  // Botón superior "Llenar Datos" activa la pestaña del editor manual
  document.getElementById("btnJumpManual").addEventListener("click", () => {
    activateTab("tab-editor");
  });

  // Al iniciar, carga el cruce real Nivel Educativo × Ingresos en el editor y en todo el tablero
  runCrossFolderCsv();
});

// ---------------- TABS & THEME ----------------
function activateTab(tabId) {
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabId));
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === tabId));
}

function initTabs() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => activateTab(btn.dataset.tab));
  });
}

function initTheme() {
  const btn = document.getElementById("btnTheme");
  const iconEl = document.getElementById("themeIcon");
  const labelEl = document.getElementById("themeLabel");
  btn.addEventListener("click", () => {
    const html = document.documentElement;
    const isDark = html.getAttribute("data-theme") === "dark";
    html.setAttribute("data-theme", isDark ? "light" : "dark");
    if (iconEl) iconEl.textContent = isDark ? "🌙" : "☀️";
    if (labelEl) labelEl.textContent = isDark ? "Oscuro" : "Proyector";
    if (state.resultado) {
      renderCharts(state.resultado);
      renderHeatmap(state.resultado);
    }
  });
}

// ---------------- TAB 1: EDITOR MANUAL (LLENAR DATOS) ----------------
function initEditorControls() {
  document.getElementById("inputNombreX").addEventListener("input", (e) => {
    state.nombre_x = e.target.value || "Variable X";
    scheduleCalculate();
  });
  document.getElementById("inputNombreY").addEventListener("input", (e) => {
    state.nombre_y = e.target.value || "Variable Y";
    scheduleCalculate();
  });

  // Botones de tamaño rápido (2x2, 3x3, 4x4)
  document.querySelectorAll(".btn-preset-dim").forEach((btn) => {
    btn.addEventListener("click", () => {
      const r = Number(btn.dataset.r);
      const c = Number(btn.dataset.c);
      const presets = {
        "2x2": {
          nx: "Asistencia", ny: "Aprobación",
          ex: ["Baja", "Alta"], ey: ["Reprobado", "Aprobado"],
          mat: [[24, 8], [6, 42]],
        },
        "3x3": {
          nx: "Nivel de Estudio", ny: "Rendimiento",
          ex: ["Bajo", "Medio", "Alto"], ey: ["Bajo", "Medio", "Alto"],
          mat: [[10, 5, 2], [4, 12, 6], [1, 5, 15]],
        },
        "4x4": {
          nx: "Nivel Educativo", ny: "Nivel de Ingresos",
          ex: ["Primaria", "Secundaria", "Técnico", "Universitario"],
          ey: ["Bajo", "Medio-Bajo", "Medio-Alto", "Alto"],
          mat: [[28, 12, 4, 1], [10, 26, 14, 4], [3, 11, 25, 13], [1, 3, 12, 27]],
        },
      };
      const p = presets[`${r}x${c}`];
      state.nombre = `Tabla Manual ${r}×${c}`;
      state.nombre_x = p.nx;
      state.nombre_y = p.ny;
      state.etiquetas_x = [...p.ex];
      state.etiquetas_y = [...p.ey];
      state.matriz = p.mat.map((row) => [...row]);
      document.getElementById("inputNombreX").value = state.nombre_x;
      document.getElementById("inputNombreY").value = state.nombre_y;
      renderEditorTable();
      calculateFromEditor();
    });
  });

  document.getElementById("btnAddRow").addEventListener("click", () => {
    if (state.matriz.length >= 10) return showAlert("Máximo 10 filas permitidas.");
    state.etiquetas_x.push(`Nivel X${state.matriz.length + 1}`);
    state.matriz.push(new Array(state.matriz[0].length).fill(5));
    state.nombre = "Tabla Ingresada Manualmente";
    renderEditorTable();
    calculateFromEditor();
  });

  document.getElementById("btnDelRow").addEventListener("click", () => {
    if (state.matriz.length <= 2) return showAlert("La tabla debe tener mínimo 2 filas.");
    state.etiquetas_x.pop();
    state.matriz.pop();
    state.nombre = "Tabla Ingresada Manualmente";
    renderEditorTable();
    calculateFromEditor();
  });

  document.getElementById("btnAddCol").addEventListener("click", () => {
    if (state.matriz[0].length >= 10) return showAlert("Máximo 10 columnas permitidas.");
    state.etiquetas_y.push(`Nivel Y${state.matriz[0].length + 1}`);
    state.matriz.forEach((r) => r.push(5));
    state.nombre = "Tabla Ingresada Manualmente";
    renderEditorTable();
    calculateFromEditor();
  });

  document.getElementById("btnDelCol").addEventListener("click", () => {
    if (state.matriz[0].length <= 2) return showAlert("La tabla debe tener mínimo 2 columnas.");
    state.etiquetas_y.pop();
    state.matriz.forEach((r) => r.pop());
    state.nombre = "Tabla Ingresada Manualmente";
    renderEditorTable();
    calculateFromEditor();
  });

  document.getElementById("btnClearMatrix").addEventListener("click", () => {
    state.matriz = state.matriz.map((r) => r.map(() => 0));
    state.nombre = "Tabla Ingresada Manualmente";
    renderEditorTable();
  });

  document.getElementById("btnSampleMatrix").addEventListener("click", () => {
    const rows = state.matriz.length;
    const cols = state.matriz[0].length;
    state.matriz = Array.from({ length: rows }, (_, i) =>
      Array.from({ length: cols }, (_, j) => {
        const dist = Math.abs((i / (rows - 1)) - (j / (cols - 1)));
        return Math.max(1, Math.round(28 * Math.exp(-3.2 * dist) + (i + j) % 4));
      })
    );
    state.nombre = `Ejemplo Generado (${rows}×${cols})`;
    renderEditorTable();
    calculateFromEditor();
  });

  document.getElementById("btnCalculate").addEventListener("click", () => {
    state.nombre = "Tabla Ingresada Manualmente";
    calculateFromEditor();
  });
}

function renderEditorTable() {
  const table = document.getElementById("editorTable");
  if (!state.matriz.length) return;
  const rows = state.matriz.length;
  const cols = state.matriz[0].length;
  const maxVal = Math.max(1, ...state.matriz.flat());

  let html = `<thead><tr><th class="corner-cell">${escapeHtml(state.nombre_x)} \ ${escapeHtml(state.nombre_y)}</th>`;
  for (let j = 0; j < cols; j++) {
    html += `<th><input class="label-input" data-axis="y" data-idx="${j}" value="${escapeHtml(state.etiquetas_y[j])}" /></th>`;
  }
  html += `<th class="total-cell">Total (n<sub>i+</sub>)</th></tr></thead><tbody>`;

  const colTotals = new Array(cols).fill(0);
  let grandTotal = 0;

  for (let i = 0; i < rows; i++) {
    let rowSum = 0;
    html += `<tr><th><input class="label-input" data-axis="x" data-idx="${i}" value="${escapeHtml(state.etiquetas_x[i])}" /></th>`;
    for (let j = 0; j < cols; j++) {
      const val = Number(state.matriz[i][j]) || 0;
      rowSum += val;
      colTotals[j] += val;
      grandTotal += val;
      const alpha = (val / maxVal) * 0.24;
      html += `<td style="background: rgba(99, 102, 241, ${alpha.toFixed(3)})">
        <input type="number" min="0" step="1" class="cell-input" data-r="${i}" data-c="${j}" value="${val}" />
      </td>`;
    }
    html += `<td class="total-cell">${rowSum}</td></tr>`;
  }

  html += `<tr><th class="total-cell">Total (n<sub>+j</sub>)</th>`;
  for (let j = 0; j < cols; j++) html += `<td class="total-cell">${colTotals[j]}</td>`;
  html += `<td class="grand-total">n = ${grandTotal}</td></tr></tbody>`;
  table.innerHTML = html;

  table.querySelectorAll(".label-input").forEach((inp) => {
    inp.addEventListener("input", (e) => {
      const idx = Number(e.target.dataset.idx);
      if (e.target.dataset.axis === "x") state.etiquetas_x[idx] = e.target.value;
      else state.etiquetas_y[idx] = e.target.value;
      scheduleCalculate();
    });
  });

  table.querySelectorAll(".cell-input").forEach((inp) => {
    inp.addEventListener("input", (e) => {
      const r = Number(e.target.dataset.r);
      const c = Number(e.target.dataset.c);
      state.matriz[r][c] = Math.max(0, parseInt(e.target.value, 10) || 0);
      state.nombre = "Tabla Ingresada Manualmente";
      document.querySelectorAll(".dataset-card").forEach((card) => card.classList.remove("selected"));
      scheduleCalculate();
    });
  });
}

function scheduleCalculate() {
  clearTimeout(calcDebounce);
  calcDebounce = setTimeout(calculateFromEditor, 280);
}

async function calculateFromEditor() {
  hideAlert();
  try {
    const resp = await fetch("/api/calcular", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nombre: state.nombre,
        nombre_x: state.nombre_x,
        nombre_y: state.nombre_y,
        etiquetas_x: state.etiquetas_x,
        etiquetas_y: state.etiquetas_y,
        matriz: state.matriz,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Error al calcular.");
    state.resultado = data;
    updateEditorTotalsOnly();
    renderDashboard(data);
  } catch (err) {
    showAlert(err.message);
  }
}

function updateEditorTotalsOnly() {
  const table = document.getElementById("editorTable");
  if (!table || !state.resultado) return;
  const rows = table.querySelectorAll("tbody tr");
  state.resultado.totales_fila.forEach((tot, i) => {
    if (rows[i]) {
      const cells = rows[i].querySelectorAll("td");
      if (cells.length) cells[cells.length - 1].textContent = tot;
    }
  });
  const lastRow = rows[rows.length - 1];
  if (lastRow) {
    const tds = lastRow.querySelectorAll("td");
    state.resultado.totales_col.forEach((tot, j) => {
      if (tds[j]) tds[j].textContent = tot;
    });
    if (tds[tds.length - 1]) tds[tds.length - 1].textContent = `n = ${state.resultado.componentes.n}`;
  }
}

// ---------------- TAB 2: CRUCE DINÁMICO CSV ----------------
function initCrossFolderCsv() {
  const selX = document.getElementById("selectVarX");
  const selY = document.getElementById("selectVarY");

  const updatePreviews = () => {
    const cat = window.VARIABLES_CATALOGO || [];
    const vx = cat.find((v) => v.archivo === selX.value);
    const vy = cat.find((v) => v.archivo === selY.value);
    document.getElementById("catsPreviewX").innerHTML = vx
      ? vx.categorias.map((c, i) => `<span class="cat-chip">${i + 1}. ${escapeHtml(c)}</span>`).join("")
      : "";
    document.getElementById("catsPreviewY").innerHTML = vy
      ? vy.categorias.map((c, i) => `<span class="cat-chip">${i + 1}. ${escapeHtml(c)}</span>`).join("")
      : "";
  };

  selX.addEventListener("change", updatePreviews);
  selY.addEventListener("change", updatePreviews);
  updatePreviews();

  document.getElementById("btnSwapVars").addEventListener("click", () => {
    const tmp = selX.value;
    selX.value = selY.value;
    selY.value = tmp;
    updatePreviews();
    runCrossFolderCsv();
  });

  document.getElementById("btnCrossNow").addEventListener("click", runCrossFolderCsv);
}

async function runCrossFolderCsv() {
  hideAlert();
  const var_x = document.getElementById("selectVarX").value;
  const var_y = document.getElementById("selectVarY").value;
  if (var_x === var_y) return showAlert("Selecciona dos variables distintas (X ≠ Y).");

  try {
    const resp = await fetch("/api/cruzar-carpeta", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ var_x, var_y }),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Error cruzando archivos CSV.");
    document.querySelectorAll(".dataset-card").forEach((c) => c.classList.remove("selected"));
    applyResultToState(data);
  } catch (err) {
    showAlert(err.message);
  }
}

// ---------------- TAB 3: CASOS DE PRUEBA ----------------
function initCasosRapidos() {
  document.querySelectorAll(".dataset-card").forEach((card) => {
    card.addEventListener("click", () => loadCaso(card.dataset.casoId));
  });
}

async function loadCaso(casoId) {
  hideAlert();
  document.querySelectorAll(".dataset-card").forEach((c) => {
    c.classList.toggle("selected", c.dataset.casoId === casoId);
  });
  try {
    const resp = await fetch(`/api/caso/${encodeURIComponent(casoId)}`);
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Error cargando caso.");
    applyResultToState(data);
  } catch (err) {
    showAlert(err.message);
  }
}

function applyResultToState(res) {
  state.nombre = res.nombre;
  state.fuente = res.fuente || "Análisis Estadístico";
  state.nombre_x = res.nombre_x;
  state.nombre_y = res.nombre_y;
  state.etiquetas_x = [...res.etiquetas_x];
  state.etiquetas_y = [...res.etiquetas_y];
  state.matriz = res.matriz.map((r) => [...r]);
  state.resultado = res;

  document.getElementById("inputNombreX").value = state.nombre_x;
  document.getElementById("inputNombreY").value = state.nombre_y;

  renderEditorTable();
  renderDashboard(res);
}

// ---------------- TAB 4: SUBIR 1 O 2 CSV ----------------
function initDualUpload() {
  const f1 = document.getElementById("csvFile1");
  const f2 = document.getElementById("csvFile2");

  document.getElementById("btnPick1").addEventListener("click", () => f1.click());
  document.getElementById("btnPick2").addEventListener("click", () => f2.click());

  f1.addEventListener("change", () => {
    document.getElementById("fileName1").textContent = f1.files[0] ? `✓ ${f1.files[0].name}` : "Ningún archivo seleccionado";
  });
  f2.addEventListener("change", () => {
    document.getElementById("fileName2").textContent = f2.files[0] ? `✓ ${f2.files[0].name}` : "Opcional si CSV 1 ya incluye X e Y";
  });

  document.getElementById("btnProcessUpload").addEventListener("click", async () => {
    hideAlert();
    if (!f1.files[0]) return showAlert("Selecciona al menos el archivo CSV 1.");
    const formData = new FormData();
    formData.append("archivo_variable1", f1.files[0]);
    if (f2.files[0]) formData.append("archivo_variable2", f2.files[0]);

    try {
      const resp = await fetch("/api/inspeccionar-csv", { method: "POST", body: formData });
      const data = await resp.json();
      if (!resp.ok) throw new Error(data.error || "Error procesando CSV.");

      if (data.modo === "matriz") {
        document.getElementById("ordinalMapper").classList.add("hidden");
        applyResultToState(data.resultado);
      } else {
        state.csvRawPayload = data;
        populateOrdinalMapper(data);
      }
    } catch (err) {
      showAlert(err.message);
    }
  });

  document.getElementById("selectColX").addEventListener("change", updateMapperOrderLists);
  document.getElementById("selectColY").addEventListener("change", updateMapperOrderLists);
  document.getElementById("btnApplyCsvOrder").addEventListener("click", applyCsvOrderAndCalculate);
}

function populateOrdinalMapper(payload) {
  const mapper = document.getElementById("ordinalMapper");
  const selX = document.getElementById("selectColX");
  const selY = document.getElementById("selectColY");
  document.getElementById("csvRecordCount").textContent = `${fmtInt(payload.total_registros)} registros`;

  selX.innerHTML = "";
  selY.innerHTML = "";
  payload.columnas.forEach((col) => {
    selX.innerHTML += `<option value="${escapeHtml(col)}">${escapeHtml(col)}</option>`;
    selY.innerHTML += `<option value="${escapeHtml(col)}">${escapeHtml(col)}</option>`;
  });
  selX.value = payload.col_x;
  selY.value = payload.col_y;

  mapper.classList.remove("hidden");
  updateMapperOrderLists();
}

function updateMapperOrderLists() {
  if (!state.csvRawPayload) return;
  const colX = document.getElementById("selectColX").value;
  const colY = document.getElementById("selectColY").value;
  state.orderX = [...(state.csvRawPayload.categorias[colX] || [])];
  state.orderY = [...(state.csvRawPayload.categorias[colY] || [])];
  renderOrderList("orderListX", state.orderX);
  renderOrderList("orderListY", state.orderY);
}

function renderOrderList(elId, items) {
  const ul = document.getElementById(elId);
  ul.innerHTML = "";
  items.forEach((item, idx) => {
    const li = document.createElement("li");
    li.className = "order-item";
    li.innerHTML = `
      <span><span class="order-rank">#${idx + 1}</span>${escapeHtml(item)}</span>
      <div class="order-btns">
        <button type="button" data-dir="-1">↑</button>
        <button type="button" data-dir="1">↓</button>
      </div>
    `;
    li.querySelectorAll("button").forEach((b) => {
      b.addEventListener("click", () => {
        const target = idx + Number(b.dataset.dir);
        if (target < 0 || target >= items.length) return;
        [items[idx], items[target]] = [items[target], items[idx]];
        renderOrderList(elId, items);
      });
    });
    ul.appendChild(li);
  });
}

async function applyCsvOrderAndCalculate() {
  if (!state.csvRawPayload) return;
  hideAlert();
  const colX = document.getElementById("selectColX").value;
  const colY = document.getElementById("selectColY").value;
  if (colX === colY) return showAlert("Elige dos columnas distintas para X e Y.");

  try {
    const resp = await fetch("/api/construir-desde-registros", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nombre: `CSV: ${state.csvRawPayload.archivo}`,
        datos_crudos: state.csvRawPayload.datos_crudos,
        col_x: colX,
        col_y: colY,
        orden_x: state.orderX,
        orden_y: state.orderY,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Error construyendo tabla.");
    applyResultToState(data);
  } catch (err) {
    showAlert(err.message);
  }
}

// ---------------- CONTROLES AUXILIARES ----------------
function initSomersSwitch() {
  document.querySelectorAll(".sw-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".sw-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.somersMode = btn.dataset.somers;
      if (state.resultado) renderSomersCard(state.resultado);
    });
  });
}

function initHeatmapControls() {
  document.querySelectorAll("#heatmapModes button").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#heatmapModes button").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.heatmapMode = btn.dataset.hm;
      if (state.resultado) renderHeatmap(state.resultado);
    });
  });
}

function initExportAndPrint() {
  document.getElementById("btnPrint").addEventListener("click", () => window.print());
  document.getElementById("btnExportCsv").addEventListener("click", async () => {
    if (!state.resultado) return;
    try {
      const resp = await fetch("/api/exportar-csv", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          matriz: state.matriz,
          etiquetas_x: state.etiquetas_x,
          etiquetas_y: state.etiquetas_y,
          nombre_x: state.nombre_x,
          nombre_y: state.nombre_y,
        }),
      });
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "tabla_contingencia_comision3.csv";
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      showAlert("No se pudo exportar el archivo CSV.");
    }
  });
}

function initProblemsSection() {
  document.querySelectorAll(".btn-toggle-sol").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById(btn.dataset.target).classList.toggle("hidden");
    });
  });
  document.querySelectorAll(".btn-load-problem").forEach((btn) => {
    btn.addEventListener("click", () => {
      loadCaso(btn.dataset.casoId);
      window.scrollTo({ top: 180, behavior: "smooth" });
    });
  });
}

// ---------------- RENDER COMPLETO DEL DASHBOARD ----------------
function renderDashboard(res) {
  const c = res.componentes;
  const m = res.medidas;
  const inf = res.inferencia;

  // Banner
  document.getElementById("activeSource").textContent = "ANÁLISIS ACTIVO · " + (res.fuente || "Cálculo en vivo");
  document.getElementById("activeTitle").textContent = res.nombre;
  document.getElementById("activeVars").textContent = `Filas (X): ${res.nombre_x}  ×  Columnas (Y): ${res.nombre_y}`;
  document.getElementById("pillDim").textContent = `${res.dimensiones.filas} × ${res.dimensiones.columnas} (m=${res.dimensiones.m})`;
  document.getElementById("pillN").textContent = fmtInt(c.n);
  document.getElementById("pillN0").textContent = fmtInt(c.n0);
  document.getElementById("pillCD").textContent = (c.C_menos_D >= 0 ? "+" : "") + fmtInt(c.C_menos_D);
  document.getElementById("pillPval").textContent = fmtP(inf.kendall.p_value);

  // 02. Las 4 tarjetas principales
  renderMeasureCard("Gamma", m.gamma, res.clasificaciones.gamma,
    `<span class="f-sym">γ = (C − D) / (C + D) = (P<sub>C</sub> − P<sub>D</sub>) / (P<sub>C</sub> + P<sub>D</sub>)</span>
     <span class="f-sub">= (${fmtInt(c.C)} − ${fmtInt(c.D)}) / (${fmtInt(c.C)} + ${fmtInt(c.D)}) = ${fmtInt(c.C_menos_D)} / ${fmtInt(c.C_mas_D)}</span>`);
  document.getElementById("ciGamma").innerHTML = inf.gamma.ee !== null
    ? `<strong>F61/F58:</strong> EE = ${fmt(inf.gamma.ee)} · IC 95% = [${fmt(inf.gamma.ic_inf)}, ${fmt(inf.gamma.ic_sup)}] · z = ${inf.gamma.z !== null ? inf.gamma.z.toFixed(2) : "—"}`
    : "EE no calculable (denominador nulo).";

  const sqrtDen = Math.sqrt(Math.max(0, c.n0_menos_TX * c.n0_menos_TY));
  renderMeasureCard("TauB", m.tau_b, res.clasificaciones.tau_b,
    `<span class="f-sym">τ<sub>b</sub> = (C − D) / √[(C + D + T<sub>y</sub>)(C + D + T<sub>x</sub>)]</span>
     <span class="f-sub">= ${fmtInt(c.C_menos_D)} / √(${fmtInt(c.n0_menos_TX)} × ${fmtInt(c.n0_menos_TY)}) = ${fmtInt(c.C_menos_D)} / ${sqrtDen.toFixed(2)}</span>`);
  document.getElementById("ciTauB").innerHTML = inf.kendall.z !== null
    ? `<strong>Prueba Kendall:</strong> Z = ${inf.kendall.z.toFixed(3)} · p = ${fmtP(inf.kendall.p_value)} · ${inf.kendall.significativo ? "Significativa (p < 0.05)" : "No significativa"}`
    : "Significancia no calculable.";

  renderSomersCard(res);

  renderMeasureCard("Epsilon", m.epsilon, res.clasificaciones.epsilon,
    `<span class="f-sym">ε = 2(C − D) / (n² − Σn<sub>ij</sub>²) = (P<sub>C</sub> − P<sub>D</sub>) / (1 − P<sub>B</sub><sup>pairs</sup>)</span>
     <span class="f-sub">= 2(${fmtInt(c.C_menos_D)}) / (${fmtInt(c.n * c.n)} − ${fmtInt(c.suma_cuadrados)}) = ${fmtInt(2 * c.C_menos_D)} / ${fmtInt(c.n2_menos_sum_sq)}</span>`);

  // Aviso especial 2x2 (F27 y Q de Yule)
  const box2 = document.getElementById("box2x2");
  if (res.caso_2x2) {
    box2.classList.remove("hidden");
    box2.innerHTML = `<strong>✨ Propiedades Especiales de Tabla 2×2 (Comisión 2 — F27 y F30):</strong>
      Diferencia de proporciones F27: <code>d(Y·X) = P(Y₁|X₁) − P(Y₁|X₂) = ${fmtSigned(res.caso_2x2.d_yx_diff_prop)}</code> ·
      <code>d(X·Y) = P(X₁|Y₁) − P(X₁|Y₂) = ${fmtSigned(res.caso_2x2.d_xy_diff_prop)}</code> ·
      Q de Yule (F30): <code>γ = Q_Yule = (n₁₁n₂₂ − n₁₂n₂₁)/(n₁₁n₂₂ + n₁₂n₂₁) = ${fmtSigned(res.caso_2x2.q_yule)}</code>.`;
  } else {
    box2.classList.add("hidden");
  }

  // 03. Familia extendida + Tabla de Inferencia F55–F61
  document.getElementById("valTauA").textContent = fmtSigned(m.tau_a);
  document.getElementById("subTauA").textContent = `${res.clasificaciones.tau_a.direccion} · ${res.clasificaciones.tau_a.fuerza}`;

  document.getElementById("valTauCKS").textContent = fmtSigned(m.tau_c_ks);
  document.getElementById("subTauCKS").textContent = `${res.clasificaciones.tau_c_ks.direccion} · ${res.clasificaciones.tau_c_ks.fuerza}`;

  document.getElementById("valTauCS").textContent = fmtSigned(m.tau_c_s);
  document.getElementById("subTauCS").textContent = `${res.clasificaciones.tau_c_s.direccion} · ${res.clasificaciones.tau_c_s.fuerza}`;

  document.getElementById("valSpearman").textContent = fmtSigned(m.spearman);
  document.getElementById("subSpearman").textContent = `${res.clasificaciones.spearman.direccion} · ${res.clasificaciones.spearman.fuerza}`;

  renderInferenceTable(res);

  // Interpretación & Jerarquía
  document.getElementById("interpretationText").textContent = res.interpretacion;
  renderTheorem(res);

  // 04. Probabilidades, Momentos (F12–F24) & Identidades (F7–F53)
  renderMoments(res);
  renderIdentities(res);

  // 05, 06, 07
  renderCharts(res);
  renderHeatmap(res);
  renderComponents(res);
}

function renderMeasureCard(suffix, val, clasif, formulaHtml) {
  const valEl = document.getElementById("val" + suffix);
  const badgeEl = document.getElementById("badge" + suffix);
  const barEl = document.getElementById("bar" + suffix);
  const formEl = document.getElementById("formula" + suffix);

  const cls = val === null ? "neutral" : val > 1e-9 ? "pos" : val < -1e-9 ? "neg" : "neutral";
  valEl.className = "m-value " + cls;
  valEl.textContent = fmtSigned(val);

  badgeEl.innerHTML = `
    <span class="chip ${cls}">${escapeHtml(clasif.direccion)}</span>
    <span class="chip">${escapeHtml(clasif.fuerza)}</span>
  `;

  if (val === null) {
    barEl.style.left = "50%";
    barEl.style.width = "0%";
  } else {
    const pct = Math.min(50, Math.abs(val) * 50);
    if (val >= 0) {
      barEl.style.left = "50%";
      barEl.style.width = pct + "%";
      barEl.style.background = "linear-gradient(90deg, #10b981, #22d3ee)";
    } else {
      barEl.style.left = (50 - pct) + "%";
      barEl.style.width = pct + "%";
      barEl.style.background = "linear-gradient(90deg, #f43f5e, #fb7185)";
    }
  }
  formEl.innerHTML = formulaHtml;
}

function renderSomersCard(res) {
  const c = res.componentes;
  const m = res.medidas;
  const inf = res.inferencia;
  let val, clasif, fHtml, ciHtml;

  if (state.somersMode === "yx") {
    val = m.somers_d_yx;
    clasif = res.clasificaciones.somers_d_yx;
    fHtml = `<span class="f-sym">d<sub>Y·X</sub> = (C − D) / (C + D + T<sub>y</sub>) = 2(C − D) / (n² − Σn<sub>i+</sub>²)</span>
             <span class="f-sub">= ${fmtInt(c.C_menos_D)} / ${fmtInt(c.n0_menos_TX)} = ${fmtInt(2 * c.C_menos_D)} / ${fmtInt(c.n2_menos_sum_ni2)}</span>`;
    ciHtml = inf.somers_d_yx.ee !== null
      ? `<strong>F56–F58:</strong> EE = ${fmt(inf.somers_d_yx.ee)} · IC 95% = [${fmt(inf.somers_d_yx.ic_inf)}, ${fmt(inf.somers_d_yx.ic_sup)}] · z = ${inf.somers_d_yx.z !== null ? inf.somers_d_yx.z.toFixed(2) : "—"}`
      : "EE no calculable.";
  } else if (state.somersMode === "xy") {
    val = m.somers_d_xy;
    clasif = res.clasificaciones.somers_d_xy;
    fHtml = `<span class="f-sym">d<sub>X·Y</sub> = (C − D) / (C + D + T<sub>x</sub>) = 2(C − D) / (n² − Σn<sub>+j</sub>²)</span>
             <span class="f-sub">= ${fmtInt(c.C_menos_D)} / ${fmtInt(c.n0_menos_TY)} = ${fmtInt(2 * c.C_menos_D)} / ${fmtInt(c.n2_menos_sum_nj2)}</span>`;
    ciHtml = inf.somers_d_xy.ee !== null
      ? `<strong>F56–F58:</strong> EE = ${fmt(inf.somers_d_xy.ee)} · IC 95% = [${fmt(inf.somers_d_xy.ic_inf)}, ${fmt(inf.somers_d_xy.ic_sup)}] · z = ${inf.somers_d_xy.z !== null ? inf.somers_d_xy.z.toFixed(2) : "—"}`
      : "EE no calculable.";
  } else {
    val = m.somers_d_sim;
    clasif = res.clasificaciones.somers_d_sim;
    fHtml = `<span class="f-sym">d<sub>sim</sub> = 2(C − D) / [(n₀ − T<sub>X</sub>) + (n₀ − T<sub>Y</sub>)]</span>
             <span class="f-sub">= ${fmtInt(2 * c.C_menos_D)} / ${fmtInt(c.n0_menos_TX + c.n0_menos_TY)}</span>`;
    ciHtml = `Media armónica ponderada de d(Y·X) y d(X·Y): siempre satisface |ε| ≤ |d<sub>sim</sub>| ≤ |τ<sub>b</sub>| ≤ |γ|.`;
  }

  renderMeasureCard("Somers", val, clasif, fHtml);
  document.getElementById("ciSomers").innerHTML = ciHtml;
  document.getElementById("somersAllRow").innerHTML = `
    <div class="somers-mini-item"><span>d(Y·X)</span><strong>${fmt(m.somers_d_yx)}</strong></div>
    <div class="somers-mini-item"><span>d(X·Y)</span><strong>${fmt(m.somers_d_xy)}</strong></div>
    <div class="somers-mini-item"><span>Simétrica</span><strong>${fmt(m.somers_d_sim)}</strong></div>
  `;
}

function renderInferenceTable(res) {
  const inf = res.inferencia;
  const rows = [
    { name: "Gamma (γ)", ref: "F58–F61 (Varianza cerrada)", obj: inf.gamma },
    { name: "Somers d(Y·X)", ref: "F56–F58 (Influencia ψ_ab)", obj: inf.somers_d_yx },
    { name: "Somers d(X·Y)", ref: "F56–F58 (Influencia ψ_ab)", obj: inf.somers_d_xy },
  ];

  let html = rows.map((r) => {
    const o = r.obj;
    const ic = o.ic_inf !== null ? `[${fmt(o.ic_inf)}, ${fmt(o.ic_sup)}]` : "N/A";
    const dec = o.p_value === null
      ? "No calculable"
      : o.significativo
        ? `<span class="sig-ok">✓ Rechaza H₀ (Significativa)</span>`
        : `<span class="sig-no">No rechaza H₀</span>`;
    return `<tr>
      <td>${r.name}</td>
      <td>${r.ref}</td>
      <td><strong>${fmtSigned(o.valor)}</strong></td>
      <td>${fmt(o.ee)}</td>
      <td>${ic}</td>
      <td>${o.z !== null ? o.z.toFixed(3) : "—"}</td>
      <td>${fmtP(o.p_value)}</td>
      <td>${dec}</td>
    </tr>`;
  }).join("");

  // Fila adicional para Tau-b (prueba Kendall)
  const k = inf.kendall;
  html += `<tr>
    <td>Tau-b (τ<sub>b</sub>)</td>
    <td>Com. 1 Sec. 9 (Prueba Kendall)</td>
    <td><strong>${fmtSigned(res.medidas.tau_b)}</strong></td>
    <td>—</td>
    <td>—</td>
    <td>${k.z !== null ? k.z.toFixed(3) : "—"}</td>
    <td>${fmtP(k.p_value)}</td>
    <td>${k.p_value === null ? "No calculable" : k.significativo ? `<span class="sig-ok">✓ Rechaza H₀ (Significativa)</span>` : `<span class="sig-no">No rechaza H₀</span>`}</td>
  </tr>`;

  document.getElementById("inferenceBody").innerHTML = html;
}

function renderTheorem(res) {
  const m = res.medidas;
  const vt = res.verificacion_teorica;
  const statusEl = document.getElementById("theoremStatus");
  const chainEl = document.getElementById("theoremChain");
  const noteEl = document.getElementById("theoremNote");

  statusEl.className = vt.universal_ok ? "status-pill ok" : "status-pill warn";
  statusEl.textContent = vt.universal_ok ? "✓ Propiedad verificada" : "Sin variación suficiente";

  const absFmt = (v) => (v === null ? "N/A" : Math.abs(v).toFixed(4));
  chainEl.innerHTML = `
    <div class="chain-item"><span>|ε| Wilson</span><strong>${absFmt(m.epsilon)}</strong></div>
    <span class="chain-op">≤</span>
    <div class="chain-item"><span>|d<sub>sim</sub>| Somers</span><strong>${absFmt(m.somers_d_sim)}</strong></div>
    <span class="chain-op">≤</span>
    <div class="chain-item"><span>|τ<sub>b</sub>| Kendall</span><strong>${absFmt(m.tau_b)}</strong></div>
    <span class="chain-op">≤</span>
    <div class="chain-item"><span>|γ| Gamma</span><strong>${absFmt(m.gamma)}</strong></div>
  `;
  noteEl.textContent = vt.nota || "No todas las medidas pudieron evaluarse en esta tabla.";
}

function renderMoments(res) {
  const p = res.probabilidades;
  const mo = res.momentos;
  const items = [
    { ref: "F13", k: "P_C = C / n₀", v: fmt(p.P_C), d: "Prob. concordante" },
    { ref: "F14", k: "P_D = D / n₀", v: fmt(p.P_D), d: "Prob. discordante" },
    { ref: "F15", k: "P_X = T_X / n₀", v: fmt(p.P_X), d: "Prob. empate en X" },
    { ref: "F16", k: "P_Y = T_Y / n₀", v: fmt(p.P_Y), d: "Prob. empate en Y" },
    { ref: "F12", k: "P_TX = Tₓ / n₀", v: fmt(p.P_TX), d: "Empate solo en X" },
    { ref: "F12", k: "P_TY = Tᵧ / n₀", v: fmt(p.P_TY), d: "Empate solo en Y" },
    { ref: "F19", k: "P_B (pairs)", v: fmt(p.P_B_pairs), d: "Misma celda (sin reemp.)" },
    { ref: "F19", k: "P_B (rep) = Σpᵢⱼ²", v: fmt(p.P_B_rep), d: "Misma celda (con reemp.)" },
    { ref: "F20", k: "Cov(X,Y) = E[XY]", v: fmtSigned(mo.Cov_XY), d: "P_C − P_D (= τ_a)" },
    { ref: "F23", k: "Var(X) = 1 − P_X", v: fmt(mo.Var_X), d: "Pares comparables X" },
    { ref: "F23", k: "Var(Y) = 1 − P_Y", v: fmt(mo.Var_Y), d: "Pares comparables Y" },
    { ref: "F24", k: "β = Cov / Var(X)", v: fmtSigned(mo.beta), d: "Pendiente (= d(Y·X))" },
  ];
  document.getElementById("momentsGrid").innerHTML = items.map((it) => `
    <div class="moment-tile">
      <div class="m-ref">${it.ref}</div>
      <div class="m-k">${it.k}</div>
      <div class="m-v">${it.v}</div>
      <div class="m-d">${it.d}</div>
    </div>
  `).join("");
}

function renderIdentities(res) {
  document.getElementById("identitiesList").innerHTML = res.identidades.map((id) => `
    <div class="id-row">
      <div class="id-left">
        <span class="id-ref">${id.ref}</span>
        <span class="id-expr">${escapeHtml(id.expresion)}</span>
      </div>
      <div class="id-right">
        <span>${escapeHtml(id.izq)} vs ${escapeHtml(id.der)}</span>
        <span class="${id.ok ? "id-check" : "id-warn"}">${id.ok ? "✓ OK" : "⚠"}</span>
      </div>
    </div>
  `).join("");
}

function renderCharts(res) {
  const isLight = document.documentElement.getAttribute("data-theme") === "light";
  const textColor = isLight ? "#334155" : "#cbd5e1";
  const gridColor = isLight ? "rgba(15, 23, 42, 0.08)" : "rgba(148, 163, 184, 0.14)";
  const m = res.medidas;
  const c = res.componentes;

  const ctx1 = document.getElementById("measuresChart").getContext("2d");
  if (measuresChart) measuresChart.destroy();
  const labels = ["Gamma (γ)", "Tau-b (τb)", "Somers d(Y·X)", "Somers d(X·Y)", "Épsilon (ε)", "Tau-a (τa)", "Tau-c KS", "Spearman (rs)"];
  const values = [m.gamma ?? 0, m.tau_b ?? 0, m.somers_d_yx ?? 0, m.somers_d_xy ?? 0, m.epsilon ?? 0, m.tau_a ?? 0, m.tau_c_ks ?? 0, m.spearman ?? 0];
  const colors = values.map((v) => (v >= 0 ? "rgba(16, 185, 129, 0.85)" : "rgba(244, 63, 94, 0.85)"));

  measuresChart = new Chart(ctx1, {
    type: "bar",
    data: { labels, datasets: [{ label: "Coeficiente", data: values, backgroundColor: colors, borderRadius: 7, barThickness: 19 }] },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { min: -1, max: 1, grid: { color: gridColor }, ticks: { color: textColor, font: { family: "JetBrains Mono" } } },
        y: { grid: { display: false }, ticks: { color: textColor, font: { weight: "600" } } },
      },
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: (ctx) => ` Valor: ${Number(ctx.raw).toFixed(4)}` } } },
    },
  });

  const ctx2 = document.getElementById("pairsChart").getContext("2d");
  if (pairsChart) pairsChart.destroy();
  document.getElementById("pairIdentityText").textContent =
    `${fmtInt(c.C)} + ${fmtInt(c.D)} + ${fmtInt(c.T_x)} + ${fmtInt(c.T_y)} + ${fmtInt(c.T_xy)} = ${fmtInt(c.n0)} (${c.verificacion_pares ? "✓ F7 Verificada" : "⚠"})`;

  pairsChart = new Chart(ctx2, {
    type: "doughnut",
    data: {
      labels: ["Concordantes (C)", "Discordantes (D)", "Empate solo X (Tₓ)", "Empate solo Y (Tᵧ)", "Empate en ambas (Tₓᵧ)"],
      datasets: [{
        data: [c.C, c.D, c.T_x, c.T_y, c.T_xy],
        backgroundColor: ["#10b981", "#f43f5e", "#6366f1", "#f59e0b", "#64748b"],
        borderWidth: 2,
        borderColor: isLight ? "#ffffff" : "#111a2e",
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "58%",
      plugins: {
        legend: { position: "right", labels: { color: textColor, boxWidth: 12, padding: 12, font: { size: 11 } } },
        tooltip: {
          callbacks: {
            label: (ctx) => ` ${ctx.label}: ${fmtInt(ctx.raw)} (${c.n0 > 0 ? ((ctx.raw / c.n0) * 100).toFixed(1) : "0.0"}%)`,
          },
        },
      },
    },
  });
}

function renderHeatmap(res) {
  const table = document.getElementById("heatmapTable");
  const mode = state.heatmapMode;
  const rows = res.matriz.length;
  const cols = res.matriz[0].length;
  const n = res.componentes.n;
  const maxFreq = Math.max(1, ...res.matriz.flat());
  const isLight = document.documentElement.getAttribute("data-theme") === "light";

  let html = `<thead><tr><th class="corner-cell">${escapeHtml(res.nombre_x)} \ ${escapeHtml(res.nombre_y)}</th>`;
  res.etiquetas_y.forEach((ey) => (html += `<th>${escapeHtml(ey)}</th>`));
  html += `<th class="total-cell">Total (n<sub>i+</sub>)</th></tr></thead><tbody>`;

  for (let i = 0; i < rows; i++) {
    html += `<tr><th class="row-head">${escapeHtml(res.etiquetas_x[i])}</th>`;
    const rTot = res.totales_fila[i] || 1;
    for (let j = 0; j < cols; j++) {
      const val = res.matriz[i][j];
      const cTot = res.totales_col[j] || 1;
      let display = String(val);
      let ratio = val / maxFreq;

      if (mode === "row") { ratio = val / rTot; display = `${(ratio * 100).toFixed(1)}%`; }
      else if (mode === "col") { ratio = val / cTot; display = `${(ratio * 100).toFixed(1)}%`; }
      else if (mode === "total") { ratio = val / Math.max(1, n); display = `${(ratio * 100).toFixed(1)}%`; }

      const bgAlpha = 0.06 + ratio * 0.72;
      const txtColor = ratio > 0.55 ? "#ffffff" : (isLight ? "#0f172a" : "#f8fafc");
      html += `<td class="hm-cell" style="background:rgba(99,102,241,${bgAlpha.toFixed(3)});color:${txtColor}" title="n(${i+1},${j+1})=${val}">${display}</td>`;
    }
    const rowEnd = mode === "row" ? "100%" : mode === "total" ? `${((res.totales_fila[i] / n) * 100).toFixed(1)}%` : res.totales_fila[i];
    html += `<td class="total-cell">${rowEnd}</td></tr>`;
  }

  html += `<tr><th class="total-cell">Total (n<sub>+j</sub>)</th>`;
  for (let j = 0; j < cols; j++) {
    const colEnd = mode === "col" ? "100%" : mode === "total" ? `${((res.totales_col[j] / n) * 100).toFixed(1)}%` : res.totales_col[j];
    html += `<td class="total-cell">${colEnd}</td>`;
  }
  html += `<td class="grand-total">${mode === "freq" ? "n = " + n : "100%"}</td></tr></tbody>`;
  table.innerHTML = html;
}

function renderComponents(res) {
  const c = res.componentes;
  const items = [
    { sym: "F1 · n", val: fmtInt(c.n), desc: "Tamaño muestral ΣΣ nᵢⱼ" },
    { sym: "F2 · n₀", val: fmtInt(c.n0), desc: "Total de pares n(n−1)/2" },
    { sym: "m = min(I,J)", val: fmtInt(c.m), desc: "Dimensión menor (para τ_c)" },
    { sym: "F8 · C", val: fmtInt(c.C), desc: "Pares concordantes" },
    { sym: "F9 · D", val: fmtInt(c.D), desc: "Pares discordantes" },
    { sym: "C − D", val: fmtInt(c.C_menos_D), desc: "Diferencia neta de pares" },
    { sym: "F7 · Tₓ (solo X)", val: fmtInt(c.T_x), desc: "Empates exclusivos en X" },
    { sym: "F7 · Tᵧ (solo Y)", val: fmtInt(c.T_y), desc: "Empates exclusivos en Y" },
    { sym: "F7 · Tₓᵧ", val: fmtInt(c.T_xy), desc: "Empates en ambas (misma celda)" },
    { sym: "F10 · T_X = Tₓ+Tₓᵧ", val: fmtInt(c.T_X), desc: "Empates totales en X" },
    { sym: "F11 · T_Y = Tᵧ+Tₓᵧ", val: fmtInt(c.T_Y), desc: "Empates totales en Y" },
    { sym: "F35 · Σnᵢⱼ²", val: fmtInt(c.suma_cuadrados), desc: "Suma de cuadrados de celdas" },
    { sym: "F25 · Σnᵢ₊²", val: fmtInt(c.sum_ni2), desc: "Suma de cuadrados de filas" },
    { sym: "F26 · Σn₊ⱼ²", val: fmtInt(c.sum_nj2), desc: "Suma de cuadrados de cols." },
  ];
  document.getElementById("componentsGrid").innerHTML = items.map((it) => `
    <div class="comp-tile">
      <div class="comp-sym">${it.sym}</div>
      <div class="comp-val">${it.val}</div>
      <div class="comp-desc">${it.desc}</div>
    </div>
  `).join("");
}
