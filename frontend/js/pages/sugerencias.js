// Sugerencias de amistad (I3): amigos de amigos a 2 grados, con afinidad
// académica. Consume GET /api/estudiantes/{carnet}/sugerencias y
// POST /api/solicitudes.
import {
  avatarHtml, avisar, cabeceraHtml, chipsHtml, errorHtml, esc,
  mensajeDeError, MUTED, skeletonHtml, vacioHtml,
} from "./i3_utils.js";

const LIMITE = 20;

export default {
  id: "sugerencias",
  title: "Sugerencias",
  icon: "sugerencias",

  async render(container, ctx) {
    const { api, ui, user } = ctx;

    container.innerHTML = `<section class="page"></section>`;
    const root = container.firstElementChild;

    const enviados = new Set();   // a quién ya se le envió solicitud desde aquí
    let sugerencias = [];

    const cabecera = () => cabeceraHtml(
      "Sugerencias de amistad",
      "Amigos de tus amigos con tu misma carrera o materias en común.",
      `<button class="btn btn-ghost" data-accion="actualizar">Actualizar</button>`
    );

    function tarjeta(s) {
      const yaEnviado = enviados.has(s.carnet);
      const comunes = s.materias_comunes ?? [];

      return `
        <article class="card" data-carnet="${esc(s.carnet)}"
                 style="display:flex;gap:12px;align-items:flex-start;flex-wrap:wrap;margin-bottom:12px">
          ${avatarHtml(ui, s.nombre)}
          <div style="flex:1;min-width:200px">
            <strong>${esc(s.nombre)}</strong>
            <div style="${MUTED}">${esc(s.carrera)} · ${esc(s.carnet)}</div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px">
              <span class="badge">${esc(s.grados_separacion)} grados</span>
              <span class="chip">${esc(s.motivo)}</span>
            </div>
            ${comunes.length ? `
              <div style="margin-top:8px">
                <span style="${MUTED}">Materias en común:</span> ${chipsHtml(comunes)}
              </div>` : ""}
          </div>
          <button class="btn btn-primary" data-accion="enviar"
                  data-carnet="${esc(s.carnet)}" ${yaEnviado ? "disabled" : ""}>
            ${yaEnviado ? "Solicitud enviada" : "Enviar solicitud"}
          </button>
        </article>`;
    }

    function pintar() {
      if (!sugerencias.length) {
        root.innerHTML = cabecera() + vacioHtml(
          "Por ahora no hay sugerencias",
          "Aparecen cuando tus amigos tienen amigos con tu carrera o tus materias.",
          `<button class="btn" data-accion="ir-directorio">Explorar el directorio</button>`
        );
        return;
      }

      root.innerHTML = cabecera() + sugerencias.map(tarjeta).join("");
    }

    async function cargar() {
      root.innerHTML = cabecera() + skeletonHtml();

      try {
        sugerencias = await api.get(
          `/estudiantes/${encodeURIComponent(user.carnet)}/sugerencias?limite=${LIMITE}`
        );
        pintar();
      } catch (error) {
        root.innerHTML = cabecera() + errorHtml(mensajeDeError(error));
      }
    }

    root.addEventListener("click", async (evento) => {
      const boton = evento.target.closest("[data-accion]");

      if (!boton || !root.contains(boton) || boton.disabled) return;

      const accion = boton.dataset.accion;

      if (accion === "actualizar" || accion === "reintentar") {
        await cargar();
      } else if (accion === "ir-directorio") {
        location.hash = "#/directorio";
      } else if (accion === "enviar") {
        const carnet = boton.dataset.carnet;
        const sugerencia = sugerencias.find((s) => s.carnet === carnet);

        boton.disabled = true;
        boton.textContent = "Enviando…";

        try {
          await api.post("/solicitudes", { receptor: carnet });
          enviados.add(carnet);
          avisar(ui, `Solicitud enviada a ${sugerencia?.nombre ?? carnet}.`, "success");
        } catch (error) {
          avisar(ui, mensajeDeError(error), "error");
        }

        pintar();
      }
    });

    await cargar();
  },
};
