// Utilidades compartidas por sugerencias.js, directorio.js y grupos.js (I3).
//
// TODO lo que depende de js/ui.js (I4) está aquí, en un solo lugar. Contrato
// que se espera de ui.js (según la guía del plan, sección 8.6):
//   ui.toast(mensaje, tipo)      tipo: "success" | "error" | "info"
//   ui.confirmar(mensaje)        devuelve una promesa que resuelve true/false
//   ui.avatar(nombre)            devuelve HTML (texto) o un elemento
//   ui.haceTiempo(fechaISO)      devuelve "Hace 5 min"
// Si la firma real es otra, se ajusta solo aquí.

export const MUTED = "color:#9aa0a6";

export function esc(valor) {
  return String(valor ?? "").replace(/[&<>"']/g, (c) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
  ));
}

// Para buscar sin importar mayúsculas ni tildes.
export function sinTildes(texto) {
  return String(texto ?? "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
}

export function iniciales(nombre) {
  const letras = String(nombre ?? "").trim().split(/\s+/).filter(Boolean);
  return ((letras[0]?.[0] ?? "?") + (letras[1]?.[0] ?? "")).toUpperCase();
}

export function mensajeDeError(error) {
  return error?.message || "No se pudo completar la acción.";
}

// ---- puntos de contacto con ui.js ------------------------------------
export function avisar(ui, mensaje, tipo = "info") {
  if (typeof ui?.toast === "function") {
    ui.toast(mensaje, tipo);
    return;
  }

  // Respaldo sin ui.js (I4): la acción no debe romperse por el aviso.
  if (tipo === "error") console.error(mensaje);
  else console.info(mensaje);
}

export function confirmar(ui, mensaje) {
  if (typeof ui?.confirmar === "function") {
    return ui.confirmar(mensaje);
  }

  return Promise.resolve(window.confirm(mensaje));
}

export function tiempo(ui, fecha) {
  return typeof ui?.haceTiempo === "function" ? ui.haceTiempo(fecha) : String(fecha ?? "");
}

export function avatarHtml(ui, nombre) {
  try {
    const avatar = typeof ui?.avatar === "function" ? ui.avatar(nombre) : null;

    if (typeof avatar === "string" && avatar) return avatar;
    if (avatar && typeof avatar.outerHTML === "string") return avatar.outerHTML;
  } catch (_) {
    // si ui.avatar falla se usa el respaldo
  }

  return `<span class="avatar" aria-hidden="true">${esc(iniciales(nombre))}</span>`;
}

// ---- piezas de HTML comunes ------------------------------------------
export function chipsHtml(lista, clase = "chip") {
  return (lista ?? []).map((t) => `<span class="${clase}">${esc(t)}</span>`).join(" ");
}

export function cabeceraHtml(titulo, subtitulo, accionesHtml = "") {
  return `
    <header style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:16px">
      <div>
        <h1 style="margin:0 0 4px">${esc(titulo)}</h1>
        <p style="margin:0;${MUTED}">${esc(subtitulo)}</p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">${accionesHtml}</div>
    </header>`;
}

export function skeletonHtml(filas = 3) {
  return Array.from({ length: filas }, () =>
    `<div class="skeleton" style="height:72px;margin-bottom:12px" aria-hidden="true"></div>`
  ).join("");
}

export function vacioHtml(titulo, detalle = "", botonesHtml = "") {
  return `
    <div class="empty" role="status">
      <p><strong>${esc(titulo)}</strong></p>
      ${detalle ? `<p style="${MUTED}">${esc(detalle)}</p>` : ""}
      ${botonesHtml}
    </div>`;
}

export function errorHtml(mensaje) {
  return `
    <div class="empty" role="alert">
      <p><strong>No se pudo cargar</strong></p>
      <p style="${MUTED}">${esc(mensaje)}</p>
      <button class="btn" data-accion="reintentar">Reintentar</button>
    </div>`;
}
