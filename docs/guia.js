"use strict";

const diameters = [0.002, 0.0063, 0.02, 0.063, 0.2, 0.63, 2, 6.3, 20, 63, 200];
const observed = [2, 4, 7, 12, 22, 41, 64, 81, 92, 98, 100];
const predictions = {
  constante: diameters.map((_, index) => Number(((100 * (index + 1)) / 11).toFixed(2))),
  cercana: [4, 7, 10, 17, 29, 47, 66, 80, 91, 96, 100],
};

const canvas = document.querySelector("#curvas-emd");
const options = document.querySelector("#opciones-emd");
const score = document.querySelector("#valor-emd");
const context = canvas.getContext("2d");
const palette = getComputedStyle(document.documentElement);
const color = (name) => palette.getPropertyValue(name).trim();
const formatScore = new Intl.NumberFormat("es-MX", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

function earthMoverDistance(curve) {
  let total = 0;
  for (let index = 0; index < diameters.length - 1; index++) {
    const weight = Math.log10(diameters[index + 1]) - Math.log10(diameters[index]);
    total += Math.abs(observed[index] - curve[index]) * weight;
  }
  return total;
}

function drawCurve(context, curve, x, y, color, dash = []) {
  context.beginPath();
  context.strokeStyle = color;
  context.lineWidth = 2;
  context.setLineDash(dash);
  context.moveTo(x(diameters[0]), y(curve[0]));
  for (let index = 1; index < diameters.length; index++) {
    const boundary = x(diameters[index]);
    context.lineTo(boundary, y(curve[index - 1]));
    context.lineTo(boundary, y(curve[index]));
  }
  context.stroke();
  context.setLineDash([]);
}

function drawAxes(canvas, context, diameterTicks, percentTicks) {
  const { width, height } = canvas.getBoundingClientRect();
  const scale = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * scale);
  canvas.height = Math.round(height * scale);
  context.scale(scale, scale);

  const left = 38;
  const right = width - 20;
  const top = 29;
  const bottom = height - 40;
  const start = Math.log10(diameters[0]);
  const range = Math.log10(diameters.at(-1)) - start;
  const x = (value) => left + ((Math.log10(value) - start) / range) * (right - left);
  const y = (value) => bottom - (value / 100) * (bottom - top);

  context.font = "12px Geist, system-ui, sans-serif";
  context.fillStyle = color("--muted");
  context.textAlign = "left";
  context.fillText("Masa acumulada (%)", left, 14);
  context.textAlign = "right";
  for (const tick of percentTicks) {
    const position = y(tick);
    context.strokeStyle = color("--line");
    context.beginPath();
    context.moveTo(left, position);
    context.lineTo(right, position);
    context.stroke();
    context.fillText(String(tick), left - 7, position + 4);
  }
  context.textAlign = "center";
  for (const index of diameterTicks) {
    context.fillText(String(diameters[index]), x(diameters[index]), bottom + 15);
  }
  context.fillText("Diámetro (mm, escala logarítmica)", (left + right) / 2, height - 6);
  return { x, y };
}

function drawChart() {
  const selected = options.querySelector("input:checked");
  const curve = predictions[selected.value];
  const result = formatScore.format(earthMoverDistance(curve));
  if (score.value !== `EMD ${result}`) score.value = `EMD ${result}`;
  canvas.setAttribute(
    "aria-label",
    `Curvas acumuladas por diámetro. ${selected.nextElementSibling.textContent}, EMD ${result}. Las áreas sombreadas representan el error por intervalo.`,
  );
  const { x, y } = drawAxes(canvas, context, [0, 2, 4, 6, 8, 10], [0, 25, 50, 75, 100]);

  context.fillStyle = color("--plot-fill");
  for (let index = 0; index < diameters.length - 1; index++) {
    const startX = x(diameters[index]);
    const realY = y(observed[index]);
    const predictedY = y(curve[index]);
    context.fillRect(
      startX,
      Math.min(realY, predictedY),
      x(diameters[index + 1]) - startX,
      Math.abs(realY - predictedY),
    );
  }
  drawCurve(context, observed, x, y, color("--ink"));
  drawCurve(context, curve, x, y, color("--accent"), [5, 3]);
}

const exampleCanvas = document.querySelector("#curva-del-ejemplo");
const exampleContext = exampleCanvas.getContext("2d");
const exampleRow = document.querySelector("#fila-del-ejemplo");

if (exampleContext) {
  const curve = exampleRow.textContent.trim().split("\n")[1].split(",").slice(1).map(Number);
  const drawExample = () => {
    const { x, y } = drawAxes(exampleCanvas, exampleContext, [0, 4, 6, 10], [0, 50, 100]);
    drawCurve(exampleContext, curve, x, y, color("--accent"));
  };
  exampleCanvas.hidden = false;
  new ResizeObserver(drawExample).observe(exampleCanvas);
  document.fonts.ready.then(drawExample);
  drawExample();
}

if (context) {
  options.hidden = false;
  canvas.hidden = false;
  document.querySelector("#leyenda-emd").hidden = false;
  options.addEventListener("change", drawChart);
  new ResizeObserver(drawChart).observe(canvas);
  document.fonts.ready.then(drawChart);
  drawChart();
}

const resultOptions = document.querySelector("#opciones-resultados");
const resultChart = document.querySelector("#grafica-resultados");
const resultTable = document.querySelector(".comparison-table");
const resultSummary = document.querySelector("#resumen-comparacion");

function updateResults() {
  const selection = resultOptions.querySelector("input:checked");
  const scores = [];

  for (const model of resultChart.querySelectorAll("[data-model]")) {
    const cell = resultTable.querySelector(
      `[data-model="${model.dataset.model}"] [data-series="${selection.value}"]`,
    );
    const value = cell.textContent.trim();
    const name = model.querySelector(".comparison-name").textContent.trim();
    model.querySelector(".result-score").textContent = value;
    model.querySelector(".track").style.setProperty("--fill", `${value}%`);
    scores.push(`${name}, ${value}`);
  }

  resultSummary.textContent = `${selection.nextElementSibling.textContent}. EMD. ${scores.join(". ")}.`;
}

resultOptions.hidden = false;
resultChart.hidden = false;
resultTable.open = false;
resultOptions.addEventListener("change", updateResults);
updateResults();

const header = document.querySelector(".topbar");
const readingProgress = document.querySelector(".reading-progress");
const sections = Array.from(header.querySelectorAll("nav a"), (link) => ({
  link,
  section: document.querySelector(link.hash),
}));
let navigationFrame = 0;

function updateNavigation() {
  navigationFrame = 0;
  const headerHeight = header.offsetHeight;
  const current = sections.findLast(
    ({ section }) => section.getBoundingClientRect().top <= headerHeight + 28,
  );
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  const fraction = scrollable > 0 ? window.scrollY / scrollable : 0;
  readingProgress.style.transform = `scaleX(${Math.min(1, Math.max(0, fraction))})`;

  for (const item of sections) {
    if (item === current) item.link.setAttribute("aria-current", "location");
    else item.link.removeAttribute("aria-current");
  }
}

function scheduleNavigation() {
  if (!navigationFrame) navigationFrame = window.requestAnimationFrame(updateNavigation);
}

new ResizeObserver(() => {
  document.documentElement.style.setProperty("--header-height", `${header.offsetHeight}px`);
  scheduleNavigation();
}).observe(header);
new ResizeObserver(scheduleNavigation).observe(document.querySelector("main"));
window.addEventListener("scroll", scheduleNavigation, { passive: true });
scheduleNavigation();

for (const block of document.querySelectorAll(".module-details pre, .example-output pre")) {
  const code = block.querySelector("code");
  const container = document.createElement("div");
  const toolbar = document.createElement("div");
  const button = document.createElement("button");
  const status = document.createElement("span");
  let feedbackTimer;

  container.className = "code-window";
  toolbar.className = "code-toolbar";
  button.className = "copy-button";
  button.type = "button";
  button.textContent = "Copiar código";
  status.className = "sr-only";
  status.setAttribute("role", "status");
  toolbar.append(button, status);
  block.before(container);
  container.append(toolbar, block);

  button.addEventListener("click", async () => {
    window.clearTimeout(feedbackTimer);
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = "Copiado";
      button.dataset.copied = "";
      status.textContent = "Código copiado al portapapeles.";
    } catch {
      const range = document.createRange();
      const selection = window.getSelection();
      range.selectNodeContents(code);
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = "Seleccionado";
      status.textContent = "Código seleccionado para copiar.";
    }
    feedbackTimer = window.setTimeout(() => {
      button.textContent = "Copiar código";
      delete button.dataset.copied;
    }, 2200);
  });
}

function openLinkedModule() {
  const target = document.getElementById(window.location.hash.slice(1));
  if (target instanceof HTMLDetailsElement) target.open = true;
}

window.addEventListener("hashchange", openLinkedModule);
openLinkedModule();
