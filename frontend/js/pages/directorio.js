// Directorio de estudiantes (I3): búsqueda en vivo, ver perfil y enviar
// solicitud. Consume GET /api/estudiantes, GET /api/estudiantes/{c}/amigos,
// GET /api/solicitudes y POST /api/solicitudes.
import {
  avatarHtml, avisar, cabeceraHtml, chipsHtml, errorHtml, esc,
  mensajeDeError, MUTED, sinTildes, skeletonHtml, vacioHtml,
} from "./i3_utils.js";

export default {
  id: "directorio",
  title: "Directorio",
  icon: "directorio",

  async render(container, ctx) {
    const { api, ui, user } = ctx;

    container.innerHTML = `<section class="page"></section>`;
    const root = container.firstElementChild;

    let estudiantes = [];
    let filtro = "";
    const amigos = new Set();
    const pendientes = new Map();     // carnet -> "enviada" | "recibida"
    const abiertos = new Set();       // perfiles desplegados

    const cabecera = () => cabeceraHtml(
      "Directorio",
      "Busca estudiantes por nombre, carnet o carrera."
    );

    function coincide(estudiante) {
      const terminos = sinTildes(filtro).split(/\s+/).filter(Boolean);
      const texto = sinTildes(
        `${estudiante.nombre} ${estudiante.carnet} ${estudiante.carrera}`
      );

      return terminos.every((t) => texto.includes(t));
    }

    function estado(estudiante) {
      if (estudiante.carnet === user.carnet) {
        return { etiqueta: "Tú", boton: "" };
      }

      if (amigos.has(estudiante.carnet)) {
        return { etiqueta: "Amigo", boton: "" };
      }

      const pendiente = pendientes.get(estudiante.carnet);

      if (pendiente === "enviada") {
        return {
          etiqueta: "",
          boton: `<button class="btn btn-primary" disabled>Solicitud enviada</button>`,
        };
      }

      if (pendiente === "recibida") {
        return {
          etiqueta: "Te envió una solicitud",
          boton: `<button class="btn" data-accion="ir-solicitudes">Ver solicitudes</button>`,
        };
      }

      return {
        etiqueta: "",
        boton: `<button class="btn btn-primary" data-accion="enviar"
                        data-carnet="${esc(estudiante.carnet)}">Enviar solicitud</button>`,
      };
    }

    function perfil(estudiante) {
      const filas = [
        ["Carnet", estudiante.carnet],
        ["Carrera", estudiante.carrera],
        ["Ciclo", estudiante.ciclo],
        ["Correo", estudiante.correo],
      ].filter(([, valor]) => valor);

      return `
        <div style="flex-basis:100%;border-top:1px solid #232830;padding-top:12px;margin-top:4px">
          ${filas.map(([k, v]) =>
            `<div><span style="${MUTED}">${esc(k)}:</span> ${esc(v)}</div>`).join("")}
          ${(estudiante.materias ?? []).length ? `
            <div style="margin-top:6px"><span style="${MUTED}">Materias:</span>
              ${chipsHtml(estudiante.materias)}</div>` : ""}
        </div>`;
    }

    function tarjeta(estudiante) {
      const { etiqueta, boton } = estado(estudiante);
      const abierto = abiertos.has(estudiante.carnet);

      return `
        <article class="card" data-carnet="${esc(estudiante.carnet)}"
                 style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:12px">
          ${avatarHtml(ui, estudiante.nombre)}
          <div style="flex:1;min-width:180px">
            <strong>${esc(estudiante.nombre)}</strong>
            ${etiqueta ? `<span class="badge">${esc(etiqueta)}</span>` : ""}
            <div style="${MUTED}">${esc(estudiante.carrera)} · ${esc(estudiante.carnet)}</div>
          </div>
          <button class="btn btn-ghost" data-accion="perfil"
                  data-carnet="${esc(estudiante.carnet)}"
                  aria-expanded="${abierto}">${abierto ? "Ocultar perfil" : "Ver perfil"}</button>
          ${boton}
          ${abierto ? perfil(estudiante) : ""}
        </article>`;
    }

    // Solo se repinta la lista, para no perder el foco del buscador.
    function pintarLista() {
      const visibles = estudiantes.filter(coincide);
      const lista = root.querySelector("#lista");
      const contador = root.querySelector("#contador");

      contador.textContent = filtro.trim()
        ? `${visibles.length} de ${estudiantes.length} estudiantes`
        : `${estudiantes.length} estudiantes`;

      lista.innerHTML = visibles.length
        ? visibles.map(tarjeta).join("")
        : vacioHtml(
            "Sin resultados",
            "Prueba con otro nombre, carnet o carrera.",
            `<button class="btn" data-accion="limpiar">Limpiar búsqueda</button>`
          );
    }

    function pintar() {
      root.innerHTML = cabecera() + `
        <input class="input" id="buscar" type="search" autocomplete="off"
               placeholder="Buscar por nombre, carnet o carrera…"
               aria-label="Buscar estudiantes" value="${esc(filtro)}"
               style="width:100%;margin-bottom:8px">
        <p id="contador" style="${MUTED}" aria-live="polite"></p>
        <div id="lista"></div>`;
      pintarLista();
    }

    async function cargar() {
      root.innerHTML = cabecera() + skeletonHtml(4);

      const carnet = encodeURIComponent(user.carnet);
      const [lista, misAmigos, enviadas, recibidas] = await Promise.allSettled([
        api.get("/estudiantes"),
        api.get(`/estudiantes/${carnet}/amigos`),
        api.get("/solicitudes?tipo=enviadas&estado=pendiente"),
        api.get("/solicitudes?tipo=recibidas&estado=pendiente"),
      ]);

      if (lista.status === "rejected") {
        root.innerHTML = cabecera() + errorHtml(mensajeDeError(lista.reason));
        return;
      }

      estudiantes = [...lista.value].sort((a, b) =>
        a.nombre.localeCompare(b.nombre, "es", { sensitivity: "base" })
      );

      // Lo demás es información de apoyo: si falla, el directorio sigue.
      amigos.clear();
      pendientes.clear();

      if (misAmigos.status === "fulfilled") {
        misAmigos.value.forEach((a) => amigos.add(a.carnet));
      }

      if (enviadas.status === "fulfilled") {
        enviadas.value.forEach((s) => pendientes.set(s.para, "enviada"));
      }

      if (recibidas.status === "fulfilled") {
        recibidas.value.forEach((s) => pendientes.set(s.de, "recibida"));
      }

      pintar();
    }

    root.addEventListener("input", (evento) => {
      if (evento.target.id === "buscar") {
        filtro = evento.target.value;
        pintarLista();
      }
    });

    root.addEventListener("click", async (evento) => {
      const boton = evento.target.closest("[data-accion]");

      if (!boton || !root.contains(boton) || boton.disabled) return;

      const { accion, carnet } = boton.dataset;

      if (accion === "reintentar") {
        await cargar();
      } else if (accion === "limpiar") {
        filtro = "";
        root.querySelector("#buscar").value = "";
        pintarLista();
        root.querySelector("#buscar").focus();
      } else if (accion === "perfil") {
        abiertos.has(carnet) ? abiertos.delete(carnet) : abiertos.add(carnet);
        pintarLista();
      } else if (accion === "ir-solicitudes") {
        location.hash = "#/solicitudes";
      } else if (accion === "enviar") {
        const estudiante = estudiantes.find((e) => e.carnet === carnet);

        boton.disabled = true;
        boton.textContent = "Enviando…";

        try {
          await api.post("/solicitudes", { receptor: carnet });
          pendientes.set(carnet, "enviada");
          avisar(ui, `Solicitud enviada a ${estudiante?.nombre ?? carnet}.`, "success");
        } catch (error) {
          avisar(ui, mensajeDeError(error), "error");
        }

        pintarLista();
      }
    });

    await cargar();
  },
};
