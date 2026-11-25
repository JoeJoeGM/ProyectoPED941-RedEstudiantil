// Grupos de trabajo (I3): lista, crear, unirse/salir, miembros y publicaciones
// del grupo. Consume /api/grupos, /api/grupos/{id}/miembros,
// /api/grupos/{id}/publicaciones y GET /api/estudiantes.
import {
  avatarHtml, avisar, cabeceraHtml, confirmar, errorHtml, esc,
  mensajeDeError, MUTED, skeletonHtml, tiempo, vacioHtml,
} from "./i3_utils.js";

export default {
  id: "grupos",
  title: "Grupos",
  icon: "grupos",

  async render(container, ctx) {
    const { api, ui, user } = ctx;
    const yo = user.carnet;

    container.innerHTML = `<section class="page"></section>`;
    const root = container.firstElementChild;

    let grupos = [];
    let grupo = null;          // detalle abierto (null = se ve la lista)
    let estudiantes = [];      // para el selector de "agregar miembro"
    let creando = false;       // formulario "Crear grupo" desplegado

    const esMiembro = (g) => g.miembros.some((m) => m.carnet === yo);
    const nombreDelCreador = (g) =>
      g.miembros.find((m) => m.carnet === g.creador)?.nombre ?? g.creador;

    // ------------------------------------------------------------------
    // Lista de grupos
    // ------------------------------------------------------------------
    function formularioCrear() {
      return `
        <div class="card" style="margin-bottom:16px">
          <label class="label" for="g-nombre">Nombre del grupo</label>
          <input class="input" id="g-nombre" maxlength="80" autocomplete="off"
                 placeholder="Ej.: Estructuras de Datos - Equipo 3" style="width:100%;margin-bottom:8px">
          <label class="label" for="g-descripcion">Descripción (opcional)</label>
          <textarea class="textarea" id="g-descripcion" maxlength="300" rows="2"
                    style="width:100%;margin-bottom:8px"></textarea>
          <div style="display:flex;gap:8px">
            <button class="btn btn-primary" data-accion="crear">Crear grupo</button>
            <button class="btn btn-ghost" data-accion="cancelar-crear">Cancelar</button>
          </div>
        </div>`;
    }

    function tarjetaGrupo(g) {
      const miembro = esMiembro(g);

      return `
        <article class="card" data-grupo="${g.id}" style="margin-bottom:12px">
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap">
            <div style="flex:1;min-width:200px">
              <strong>${esc(g.nombre)}</strong>
              ${miembro ? `<span class="badge">Miembro</span>` : ""}
              ${g.descripcion ? `<p style="margin:4px 0;${MUTED}">${esc(g.descripcion)}</p>` : ""}
              <div style="${MUTED}">${g.total_miembros} ${g.total_miembros === 1 ? "miembro" : "miembros"}
                · Creado por ${esc(nombreDelCreador(g))}</div>
            </div>
            <div style="display:flex;gap:8px;align-items:flex-start;flex-wrap:wrap">
              <button class="btn" data-accion="abrir" data-id="${g.id}">Abrir</button>
              ${miembro
                ? `<button class="btn btn-ghost" data-accion="salir" data-id="${g.id}">Salir</button>`
                : `<button class="btn btn-primary" data-accion="unirse" data-id="${g.id}">Unirme</button>`}
            </div>
          </div>
        </article>`;
    }

    function pintarLista() {
      const nuevo = `<button class="btn btn-primary" data-accion="nuevo">Crear grupo</button>`;

      root.innerHTML = cabeceraHtml(
        "Grupos de trabajo",
        "Colabora con otros estudiantes y comparte avances.",
        creando ? "" : nuevo
      ) + (creando ? formularioCrear() : "") + (
        grupos.length
          ? grupos.map(tarjetaGrupo).join("")
          : vacioHtml(
              "Todavía no hay grupos",
              "Crea el primero y agrega a tu equipo.",
              creando ? "" : nuevo
            )
      );

      if (creando) root.querySelector("#g-nombre").focus();
    }

    async function cargarLista() {
      grupo = null;
      root.innerHTML = cabeceraHtml("Grupos de trabajo", "") + skeletonHtml();

      try {
        grupos = await api.get("/grupos");
        pintarLista();
      } catch (error) {
        root.innerHTML = cabeceraHtml("Grupos de trabajo", "") + errorHtml(mensajeDeError(error));
      }
    }

    // ------------------------------------------------------------------
    // Detalle de un grupo
    // ------------------------------------------------------------------
    function filaMiembro(m) {
      const esCreador = m.carnet === grupo.creador;
      const puedeQuitar = yo === grupo.creador && m.carnet !== yo;

      return `
        <li class="list-item" style="display:flex;gap:10px;align-items:center;padding:6px 0">
          ${avatarHtml(ui, m.nombre)}
          <div style="flex:1">
            <strong>${esc(m.nombre)}</strong>${m.carnet === yo ? " (tú)" : ""}
            ${esCreador ? `<span class="badge">Creador</span>` : ""}
            <div style="${MUTED}">${esc(m.carnet)}</div>
          </div>
          ${puedeQuitar
            ? `<button class="btn btn-danger" data-accion="quitar"
                       data-carnet="${esc(m.carnet)}" data-nombre="${esc(m.nombre)}">Quitar</button>`
            : ""}
        </li>`;
    }

    function selectorAgregar() {
      const enGrupo = new Set(grupo.miembros.map((m) => m.carnet));
      const candidatos = estudiantes
        .filter((e) => !enGrupo.has(e.carnet))
        .sort((a, b) => a.nombre.localeCompare(b.nombre, "es", { sensitivity: "base" }));

      if (!candidatos.length) {
        return `<p style="${MUTED}">Todos los estudiantes ya están en el grupo.</p>`;
      }

      return `
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">
          <select class="input" id="g-agregar" aria-label="Agregar estudiante al grupo" style="flex:1;min-width:180px">
            <option value="">Agregar estudiante…</option>
            ${candidatos.map((e) =>
              `<option value="${esc(e.carnet)}">${esc(e.nombre)} (${esc(e.carnet)})</option>`).join("")}
          </select>
          <button class="btn" data-accion="agregar">Agregar</button>
        </div>`;
    }

    function publicacion(p) {
      return `
        <article class="card" style="margin-bottom:10px">
          <div style="display:flex;gap:8px;align-items:center;margin-bottom:6px">
            ${avatarHtml(ui, p.autor_nombre)}
            <strong>${esc(p.autor_nombre)}</strong>
            <span style="${MUTED}">${esc(tiempo(ui, p.fecha))}</span>
          </div>
          <div style="white-space:pre-wrap">${esc(p.contenido)}</div>
        </article>`;
    }

    function pintarDetalle() {
      const miembro = esMiembro(grupo);
      const publicaciones = grupo.publicaciones ?? [];

      root.innerHTML = `
        <button class="btn btn-ghost" data-accion="volver" style="margin-bottom:12px">← Todos los grupos</button>
        ${cabeceraHtml(
          grupo.nombre,
          grupo.descripcion || "Sin descripción.",
          miembro
            ? `<button class="btn btn-ghost" data-accion="salir" data-id="${grupo.id}">Salir del grupo</button>`
            : `<button class="btn btn-primary" data-accion="unirse" data-id="${grupo.id}">Unirme al grupo</button>`
        )}
        <section class="card" style="margin-bottom:16px" aria-label="Miembros">
          <h2 style="margin-top:0">Miembros (${grupo.total_miembros})</h2>
          <ul style="list-style:none;margin:0;padding:0">${grupo.miembros.map(filaMiembro).join("")}</ul>
          ${miembro ? selectorAgregar() : ""}
        </section>
        <section aria-label="Publicaciones del grupo">
          <h2>Publicaciones</h2>
          ${miembro ? `
            <div class="card" style="margin-bottom:12px">
              <textarea class="textarea" id="g-contenido" rows="3" style="width:100%;margin-bottom:8px"
                        placeholder="Comparte un avance con el grupo…" aria-label="Nueva publicación"></textarea>
              <button class="btn btn-primary" data-accion="publicar">Publicar</button>
            </div>` : `<p style="${MUTED}">Únete al grupo para publicar.</p>`}
          ${publicaciones.length
            ? publicaciones.map(publicacion).join("")
            : vacioHtml("Aún no hay publicaciones", miembro ? "Sé el primero en publicar." : "")}
        </section>`;
    }

    async function abrir(id) {
      root.innerHTML = cabeceraHtml("Grupo", "") + skeletonHtml();

      try {
        const [detalle, lista] = await Promise.all([
          api.get(`/grupos/${id}`),
          api.get("/estudiantes").catch(() => []),   // solo apoya al selector
        ]);

        grupo = detalle;
        estudiantes = lista;
        pintarDetalle();
      } catch (error) {
        // Si el grupo ya no existe (p. ej. se eliminó al quedar vacío) se
        // vuelve a la lista en vez de dejar una pantalla rota.
        avisar(ui, mensajeDeError(error), "error");
        await cargarLista();
      }
    }

    async function refrescar() {
      return grupo ? abrir(grupo.id) : cargarLista();
    }

    // ------------------------------------------------------------------
    // Acciones
    // ------------------------------------------------------------------
    async function ejecutar(boton, textoEnCurso, tarea, mensajeOk) {
      boton.disabled = true;
      const original = boton.textContent;
      boton.textContent = textoEnCurso;

      try {
        await tarea();
        if (mensajeOk) avisar(ui, mensajeOk, "success");
        return true;
      } catch (error) {
        avisar(ui, mensajeDeError(error), "error");
        boton.disabled = false;
        boton.textContent = original;
        return false;
      }
    }

    root.addEventListener("keydown", (evento) => {
      if (evento.key === "Enter" && evento.target.id === "g-nombre") {
        root.querySelector('[data-accion="crear"]')?.click();
      }
    });

    root.addEventListener("click", async (evento) => {
      const boton = evento.target.closest("[data-accion]");

      if (!boton || !root.contains(boton) || boton.disabled) return;

      const { accion, id, carnet, nombre } = boton.dataset;

      switch (accion) {
        case "reintentar":
          await refrescar();
          break;

        case "nuevo":
          creando = true;
          pintarLista();
          break;

        case "cancelar-crear":
          creando = false;
          pintarLista();
          break;

        case "crear": {
          const nombreGrupo = root.querySelector("#g-nombre").value;
          const descripcion = root.querySelector("#g-descripcion").value;
          let creado = null;

          const ok = await ejecutar(boton, "Creando…", async () => {
            creado = await api.post("/grupos", { nombre: nombreGrupo, descripcion });
          }, "Grupo creado.");

          if (ok) {
            creando = false;
            await abrir(creado.id);
          }
          break;
        }

        case "abrir":
          await abrir(id);
          break;

        case "volver":
          await cargarLista();
          break;

        case "unirse": {
          const ok = await ejecutar(boton, "Uniéndote…", () =>
            api.post(`/grupos/${id}/miembros`, { carnet: yo }), "Te uniste al grupo.");
          if (ok) await refrescar();
          break;
        }

        case "salir": {
          if (!(await confirmar(ui, "¿Seguro que quieres salir del grupo?"))) break;

          const ok = await ejecutar(boton, "Saliendo…", () =>
            api.del(`/grupos/${id}/miembros/${encodeURIComponent(yo)}`), "Saliste del grupo.");
          if (ok) await cargarLista();
          break;
        }

        case "quitar": {
          if (!(await confirmar(ui, `¿Quitar a ${nombre} del grupo?`))) break;

          const ok = await ejecutar(boton, "Quitando…", () =>
            api.del(`/grupos/${grupo.id}/miembros/${encodeURIComponent(carnet)}`),
            `${nombre} ya no está en el grupo.`);
          if (ok) await abrir(grupo.id);
          break;
        }

        case "agregar": {
          const elegido = root.querySelector("#g-agregar").value;

          if (!elegido) {
            avisar(ui, "Elige un estudiante para agregarlo.", "info");
            break;
          }

          const ok = await ejecutar(boton, "Agregando…", () =>
            api.post(`/grupos/${grupo.id}/miembros`, { carnet: elegido }), "Estudiante agregado.");
          if (ok) await abrir(grupo.id);
          break;
        }

        case "publicar": {
          const campo = root.querySelector("#g-contenido");

          if (!campo.value.trim()) {
            avisar(ui, "Escribe algo antes de publicar.", "info");
            break;
          }

          const ok = await ejecutar(boton, "Publicando…", () =>
            api.post(`/grupos/${grupo.id}/publicaciones`, { contenido: campo.value }),
            "Publicado en el grupo.");
          if (ok) await abrir(grupo.id);
          break;
        }
      }
    });

    await cargarLista();
  },
};
