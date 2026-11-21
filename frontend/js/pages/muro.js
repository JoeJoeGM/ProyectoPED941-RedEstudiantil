
function escapar(texto) {
  return String(texto ?? "").replace(/[&<>"']/g, (caracter) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[caracter]);
}

function fechaRelativa(fecha) {
  const valor = new Date(fecha);

  if (Number.isNaN(valor.getTime())) {
    return "Fecha no disponible";
  }

  return valor.toLocaleString("es-SV", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export default {
  id: "muro",
  title: "Muro",

  async render(container, { api, user }) {
    const publicaciones = [];
    let recientes = [];
    let publicacionSeleccionada = null;
    let resolverConfirmacion = null;
    let temporizadorNotificacion = null;

    const LIMITE_PUBLICACIONES = 5;
    const LIMITE_CON_VERIFICACION = LIMITE_PUBLICACIONES + 1;

    let ultimoId = null;
    let hayMasPublicaciones = false;
    let cargandoMas = false;

    // Estado del buscador.
    let modoBusqueda = false;
    let terminoBusqueda = "";

    const carnetUsuario = user?.carnet || user?.codigo || "";

    container.innerHTML = `
      <section class="page" style="max-width:900px;margin:auto;">
        <h1>Muro estudiantil</h1>
        <p>Comparte novedades con la comunidad estudiantil.</p>

        <div
          id="notificacion-muro"
          role="status"
          aria-live="polite"
          style="
            display:none;
            padding:14px 18px;
            border-radius:10px;
            margin:15px 0;
            font-weight:500;
          "
        ></div>

        <section style="
          background:#14171c;
          padding:20px;
          border-radius:12px;
          margin:20px 0;
        ">
          <h2>Crear publicación</h2>

          <form id="form-publicacion">
            <textarea
              id="contenido-publicacion"
              maxlength="2000"
              required
              placeholder="¿Qué deseas compartir?"
              style="
                width:100%;
                min-height:110px;
                box-sizing:border-box;
                padding:12px;
                border-radius:8px;
                background:#0b0d10;
                color:#e8eaed;
                border:1px solid #3b414a;
                resize:vertical;
              "
            ></textarea>

            <div style="
              display:flex;
              justify-content:space-between;
              align-items:center;
              gap:12px;
              flex-wrap:wrap;
              margin-top:12px;
            ">
              <small id="contador-caracteres" style="color:#aab2bd;">
                0 / 2000
              </small>

              <button type="submit" id="btn-publicar">
                Publicar
              </button>
            </div>
          </form>
        </section>

        <section style="
          background:#14171c;
          padding:18px;
          border-radius:12px;
          margin-bottom:20px;
        ">
          <h2>Publicaciones recientes</h2>
          <div id="lista-recientes">Cargando...</div>
        </section>

        <section>
          <h2>Publicaciones</h2>

          <form
            id="form-busqueda"
            style="
              display:flex;
              gap:10px;
              flex-wrap:wrap;
              margin:15px 0;
            "
          >
            <input
              type="search"
              id="input-busqueda"
              placeholder="Buscar publicaciones por palabras o frases..."
              aria-label="Buscar publicaciones"
              style="
                flex:1;
                min-width:200px;
                box-sizing:border-box;
                padding:12px;
                border-radius:8px;
                background:#14171c;
                color:#e8eaed;
                border:1px solid #3b414a;
              "
            />

            <button type="submit" id="btn-buscar">
              Buscar
            </button>

            <button
              type="button"
              id="btn-limpiar-busqueda"
              style="
                display:none;
                padding:10px 15px;
                border-radius:8px;
                cursor:pointer;
              "
            >
              Limpiar búsqueda
            </button>
          </form>

          <div
            id="estado-muro"
            role="status"
            aria-live="polite"
          >
            Cargando publicaciones...
          </div>

          <div id="lista-publicaciones"></div>

          <div
            id="contenedor-cargar-mas"
            style="
              display:none;
              justify-content:center;
              margin:22px 0;
            "
          >
            <button
              type="button"
              id="btn-cargar-mas"
              style="
                padding:12px 24px;
                border-radius:8px;
                cursor:pointer;
              "
            >
              Cargar más publicaciones
            </button>
          </div>

          <p
            id="fin-publicaciones"
            style="
              display:none;
              text-align:center;
              color:#aab2bd;
              margin:20px 0;
            "
          >
            Ya has visto todas las publicaciones.
          </p>
        </section>

        <section
          id="navegacion-publicaciones"
          style="
            display:none;
            background:#14171c;
            padding:20px;
            border-radius:12px;
            margin-top:20px;
          "
        >
          <h2>Explorar publicaciones</h2>
          <div id="detalle-navegacion"></div>
        </section>

        <div
          id="modal-confirmacion"
          style="
            display:none;
            position:fixed;
            inset:0;
            z-index:10000;
            background:rgba(0,0,0,0.75);
            justify-content:center;
            align-items:center;
            padding:20px;
          "
        >
          <div style="
            width:100%;
            max-width:400px;
            background:#1b2028;
            border:1px solid #3b414a;
            border-radius:14px;
            padding:24px;
            box-sizing:border-box;
            box-shadow:0 15px 40px rgba(0,0,0,0.4);
          ">
            <h2 style="margin-top:0;">Eliminar publicación</h2>

            <p style="color:#c5cbd3;line-height:1.5;">
              ¿Estás segura de que deseas eliminar esta publicación?
              Esta acción no se puede deshacer.
            </p>

            <div style="
              display:flex;
              justify-content:flex-end;
              gap:10px;
              flex-wrap:wrap;
              margin-top:24px;
            ">
              <button
                type="button"
                id="cancelar-eliminacion"
                style="
                  background:#343b46;
                  color:white;
                  border:0;
                  padding:10px 16px;
                  border-radius:8px;
                  cursor:pointer;
                "
              >
                Cancelar
              </button>

              <button
                type="button"
                id="confirmar-eliminacion"
                style="
                  background:#c0392b;
                  color:white;
                  border:0;
                  padding:10px 16px;
                  border-radius:8px;
                  cursor:pointer;
                "
              >
                Sí, eliminar
              </button>
            </div>
          </div>
        </div>
      </section>
    `;

    const form = container.querySelector("#form-publicacion");
    const textarea = container.querySelector("#contenido-publicacion");
    const botonPublicar = container.querySelector("#btn-publicar");
    const contador = container.querySelector("#contador-caracteres");

    const lista = container.querySelector("#lista-publicaciones");
    const estado = container.querySelector("#estado-muro");
    const listaRecientes = container.querySelector("#lista-recientes");

    const notificacion = container.querySelector("#notificacion-muro");

    const formularioBusqueda = container.querySelector("#form-busqueda");
    const inputBusqueda = container.querySelector("#input-busqueda");
    const botonBuscar = container.querySelector("#btn-buscar");
    const botonLimpiarBusqueda = container.querySelector(
      "#btn-limpiar-busqueda"
    );

    const contenedorCargarMas = container.querySelector(
      "#contenedor-cargar-mas"
    );

    const botonCargarMas = container.querySelector("#btn-cargar-mas");
    const finPublicaciones = container.querySelector("#fin-publicaciones");

    const seccionNavegacion = container.querySelector(
      "#navegacion-publicaciones"
    );

    const detalleNavegacion = container.querySelector(
      "#detalle-navegacion"
    );

    const modal = container.querySelector("#modal-confirmacion");
    const botonCancelar = container.querySelector("#cancelar-eliminacion");
    const botonConfirmar = container.querySelector("#confirmar-eliminacion");

    function mostrarNotificacion(mensaje, tipo = "exito") {
      clearTimeout(temporizadorNotificacion);

      const estilos = {
        exito: {
          fondo: "#153b2b",
          borde: "#26734d",
          texto: "#a8f0c6",
        },
        error: {
          fondo: "#451f24",
          borde: "#a83d49",
          texto: "#ffc1c7",
        },
        info: {
          fondo: "#19334b",
          borde: "#3476a8",
          texto: "#b8ddff",
        },
      };

      const estilo = estilos[tipo] || estilos.info;

      notificacion.textContent = mensaje;
      notificacion.style.display = "block";
      notificacion.style.background = estilo.fondo;
      notificacion.style.border = `1px solid ${estilo.borde}`;
      notificacion.style.color = estilo.texto;

      temporizadorNotificacion = setTimeout(() => {
        notificacion.style.display = "none";
      }, 4000);
    }

    function tarjeta(publicacion, opciones = {}) {
      const mostrarEliminar = opciones.mostrarEliminar ?? true;
      const seleccionable = opciones.seleccionable ?? true;

      const esPropia = publicacion.carnet === carnetUsuario;

      return `
        <article
          ${seleccionable ? `data-seleccionar="${escapar(publicacion.id)}"` : ""}
          style="
            background:#14171c;
            padding:20px;
            border-radius:12px;
            margin-bottom:15px;
            ${seleccionable ? "cursor:pointer;" : ""}
            border:1px solid #292f38;
            transition:border-color 0.2s;
          "
          ${seleccionable ? 'title="Selecciona para explorar esta publicación"' : ""}
        >
          <div style="
            display:flex;
            justify-content:space-between;
            gap:12px;
            flex-wrap:wrap;
          ">
            <div>
              <strong>${escapar(publicacion.autor_nombre)}</strong>

              <div style="color:#aab2bd;font-size:13px;">
                ${escapar(publicacion.carnet)}
              </div>

              ${
                publicacion.autor_carrera
                  ? `
                    <div style="color:#aab2bd;font-size:13px;">
                      ${escapar(publicacion.autor_carrera)}
                    </div>
                  `
                  : ""
              }
            </div>

            <small style="color:#aab2bd;">
              ${escapar(fechaRelativa(publicacion.fecha))}
            </small>
          </div>

          <p style="white-space:pre-wrap;line-height:1.6;">
            ${escapar(publicacion.contenido)}
          </p>

          <div style="
            display:flex;
            justify-content:space-between;
            align-items:center;
            gap:10px;
            flex-wrap:wrap;
            margin-top:12px;
          ">
            ${
              seleccionable
                ? `
                  <small style="color:#7e9fc0;">
                    Selecciona la publicación para explorarla
                  </small>
                `
                : ""
            }

            ${
              mostrarEliminar && esPropia
                ? `
                  <button
                    type="button"
                    data-eliminar="${escapar(publicacion.id)}"
                    title="Eliminar publicación"
                    aria-label="Eliminar publicación"
                    style="
                      background:transparent;
                      border:1px solid #71343a;
                      color:#ff8585;
                      border-radius:8px;
                      padding:8px 11px;
                      cursor:pointer;
                    "
                  >
                    🗑 Eliminar
                  </button>
                `
                : ""
            }
          </div>
        </article>
      `;
    }

    function actualizarBotonCargarMas() {
      contenedorCargarMas.style.display =
        !modoBusqueda && hayMasPublicaciones ? "flex" : "none";

      finPublicaciones.style.display =
        !modoBusqueda && publicaciones.length > 0 && !hayMasPublicaciones
          ? "block"
          : "none";
    }

    function mostrarPublicaciones() {
      lista.innerHTML = publicaciones
        .map((publicacion) => tarjeta(publicacion))
        .join("");
    }

    function mostrarConfirmacion() {
      modal.style.display = "flex";

      return new Promise((resolve) => {
        resolverConfirmacion = resolve;
      });
    }

    function cerrarConfirmacion(resultado) {
      modal.style.display = "none";

      if (resolverConfirmacion) {
        resolverConfirmacion(resultado);
        resolverConfirmacion = null;
      }
    }

    async function cargarRecientes() {
      try {
        recientes = await api.get("/publicaciones/recientes");

        if (!recientes.length) {
          listaRecientes.textContent = "Todavía no hay publicaciones.";
          return;
        }

        listaRecientes.innerHTML = recientes
          .map((publicacion) =>
            tarjeta(publicacion, {
              mostrarEliminar: false,
              seleccionable: false,
            })
          )
          .join("");

      } catch (error) {
        listaRecientes.textContent =
          error.message ||
          "No se pudieron cargar las publicaciones recientes.";
      }
    }

    async function cargarPublicaciones() {
      modoBusqueda = false;
      terminoBusqueda = "";

      inputBusqueda.value = "";
      botonLimpiarBusqueda.style.display = "none";
      botonBuscar.disabled = false;
      botonBuscar.textContent = "Buscar";

      estado.textContent = "Cargando publicaciones...";
      lista.innerHTML = "";
      contenedorCargarMas.style.display = "none";
      finPublicaciones.style.display = "none";

      publicaciones.length = 0;
      ultimoId = null;
      hayMasPublicaciones = false;

      try {
        const pagina = await api.get(
          `/publicaciones?limite=${LIMITE_CON_VERIFICACION}`
        );

        const primerasPublicaciones = pagina.slice(
          0,
          LIMITE_PUBLICACIONES
        );

        publicaciones.push(...primerasPublicaciones);

        hayMasPublicaciones = pagina.length > LIMITE_PUBLICACIONES;

        if (publicaciones.length > 0) {
          ultimoId = publicaciones[publicaciones.length - 1].id;
          estado.textContent = "";
          mostrarPublicaciones();
        } else {
          estado.textContent = "Todavía no hay publicaciones.";
        }

        actualizarBotonCargarMas();

      } catch (error) {
        estado.textContent =
          error.message || "No se pudieron cargar las publicaciones.";
      }
    }

    async function buscarPublicaciones(evento) {
      if (evento) {
        evento.preventDefault();
      }

      const texto = inputBusqueda.value.trim();

      if (!texto) {
        mostrarNotificacion(
          "Escribe una palabra o frase para buscar.",
          "error"
        );
        inputBusqueda.focus();
        return;
      }

      modoBusqueda = true;
      terminoBusqueda = texto;

      botonBuscar.disabled = true;
      botonBuscar.textContent = "Buscando...";
      botonLimpiarBusqueda.style.display = "inline-block";

      estado.textContent = "Buscando publicaciones...";
      lista.innerHTML = "";
      contenedorCargarMas.style.display = "none";
      finPublicaciones.style.display = "none";

      publicaciones.length = 0;
      ultimoId = null;
      hayMasPublicaciones = false;

      try {
        const resultados = await api.get(
          `/publicaciones/buscar?q=${encodeURIComponent(texto)}`
        );

        publicaciones.push(...resultados);

        if (publicaciones.length > 0) {
          estado.textContent =
            `Se encontraron ${publicaciones.length} publicación(es) para "${texto}".`;

          mostrarPublicaciones();
        } else {
          estado.textContent =
            `No se encontraron publicaciones que coincidan con "${texto}".`;
        }

        actualizarBotonCargarMas();

      } catch (error) {
        estado.textContent =
          error.message || "No se pudo realizar la búsqueda.";

      } finally {
        botonBuscar.disabled = false;
        botonBuscar.textContent = "Buscar";
      }
    }

    async function cargarMasPublicaciones() {
      if (
        modoBusqueda ||
        cargandoMas ||
        !hayMasPublicaciones ||
        ultimoId === null
      ) {
        return;
      }

      cargandoMas = true;
      botonCargarMas.disabled = true;
      botonCargarMas.textContent = "Cargando...";

      try {
        const pagina = await api.get(
          `/publicaciones?limite=${LIMITE_CON_VERIFICACION}&antes_de=${encodeURIComponent(ultimoId)}`
        );

        const nuevasPublicaciones = pagina.slice(
          0,
          LIMITE_PUBLICACIONES
        );

        const idsExistentes = new Set(
          publicaciones.map((publicacion) => Number(publicacion.id))
        );

        const publicacionesNuevas = nuevasPublicaciones.filter(
          (publicacion) => !idsExistentes.has(Number(publicacion.id))
        );

        publicaciones.push(...publicacionesNuevas);

        hayMasPublicaciones = pagina.length > LIMITE_PUBLICACIONES;

        if (publicacionesNuevas.length > 0) {
          ultimoId = publicacionesNuevas[
            publicacionesNuevas.length - 1
          ].id;

          mostrarPublicaciones();
        } else {
          hayMasPublicaciones = false;
        }

        actualizarBotonCargarMas();

      } catch (error) {
        mostrarNotificacion(
          error.message || "No se pudieron cargar más publicaciones.",
          "error"
        );

      } finally {
        cargandoMas = false;
        botonCargarMas.disabled = false;
        botonCargarMas.textContent = "Cargar más publicaciones";
      }
    }

    async function crearPublicacion(evento) {
      evento.preventDefault();

      const contenido = textarea.value.trim();

      if (!contenido) {
        mostrarNotificacion(
          "Escribe algo antes de publicar.",
          "error"
        );
        textarea.focus();
        return;
      }

      botonPublicar.disabled = true;
      botonPublicar.textContent = "Publicando...";

      try {
        await api.post("/publicaciones", { contenido });

        textarea.value = "";
        contador.textContent = "0 / 2000";

        mostrarNotificacion(
          "¡Tu publicación se creó correctamente!",
          "exito"
        );

        await cargarPublicaciones();
        await cargarRecientes();

      } catch (error) {
        mostrarNotificacion(
          error.message || "No se pudo crear la publicación.",
          "error"
        );

      } finally {
        botonPublicar.disabled = false;
        botonPublicar.textContent = "Publicar";
      }
    }

    async function actualizarVistaActual() {
      if (modoBusqueda && terminoBusqueda) {
        inputBusqueda.value = terminoBusqueda;
        await buscarPublicaciones();
      } else {
        await cargarPublicaciones();
      }

      await cargarRecientes();
    }

    async function eliminarPublicacion(id) {
      const confirmar = await mostrarConfirmacion();

      if (!confirmar) return;

      botonConfirmar.disabled = true;
      botonConfirmar.textContent = "Eliminando...";

      try {
        await api.del(`/publicaciones/${id}`);

        if (Number(publicacionSeleccionada) === Number(id)) {
          publicacionSeleccionada = null;
          seccionNavegacion.style.display = "none";
        }

        await actualizarVistaActual();

        mostrarNotificacion(
          "La publicación se eliminó correctamente.",
          "exito"
        );

      } catch (error) {
        mostrarNotificacion(
          error.message || "No se pudo eliminar la publicación.",
          "error"
        );

      } finally {
        botonConfirmar.disabled = false;
        botonConfirmar.textContent = "Sí, eliminar";
      }
    }

    async function navegarPublicacion(id) {
      try {
        const resultado = await api.get(
          `/publicaciones/${id}/vecinos`
        );

        publicacionSeleccionada = id;
        seccionNavegacion.style.display = "block";

        detalleNavegacion.innerHTML = `
          <p style="color:#aab2bd;">
            Publicación seleccionada
          </p>

          ${tarjeta(resultado.actual, {
            mostrarEliminar: false,
            seleccionable: false,
          })}

          <div style="
            display:flex;
            justify-content:space-between;
            align-items:center;
            gap:12px;
            flex-wrap:wrap;
          ">
            ${
              resultado.anterior
                ? `
                  <button
                    type="button"
                    data-vecinos="${escapar(resultado.anterior.id)}"
                  >
                    ← Anterior
                  </button>
                `
                : "<span style='color:#aab2bd;'>No hay publicación anterior.</span>"
            }

            ${
              resultado.siguiente
                ? `
                  <button
                    type="button"
                    data-vecinos="${escapar(resultado.siguiente.id)}"
                  >
                    Siguiente →
                  </button>
                `
                : "<span style='color:#aab2bd;'>No hay publicación siguiente.</span>"
            }
          </div>
        `;

        seccionNavegacion.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });

      } catch (error) {
        mostrarNotificacion(
          error.message || "No se pudo explorar la publicación.",
          "error"
        );
      }
    }

    // Contador de caracteres.
    textarea.addEventListener("input", () => {
      contador.textContent = `${textarea.value.length} / 2000`;
    });

    // Crear publicación.
    form.addEventListener("submit", crearPublicacion);

    // Buscar publicaciones.
    formularioBusqueda.addEventListener("submit", buscarPublicaciones);

    // Limpiar búsqueda y regresar al muro completo.
    botonLimpiarBusqueda.addEventListener("click", async () => {
      inputBusqueda.value = "";
      await cargarPublicaciones();
      inputBusqueda.focus();
    });

    // Cargar las siguientes cinco publicaciones.
    botonCargarMas.addEventListener("click", cargarMasPublicaciones);

    // Confirmación personalizada.
    botonCancelar.addEventListener("click", () => {
      cerrarConfirmacion(false);
    });

    botonConfirmar.addEventListener("click", () => {
      cerrarConfirmacion(true);
    });

    // Cerrar si se pulsa fuera de la ventana.
    modal.addEventListener("click", (evento) => {
      if (evento.target === modal) {
        cerrarConfirmacion(false);
      }
    });

    // Eventos de las publicaciones.
    container.addEventListener("click", async (evento) => {
      const botonEliminar = evento.target.closest("[data-eliminar]");
      const botonVecinos = evento.target.closest("[data-vecinos]");
      const tarjetaSeleccionada = evento.target.closest("[data-seleccionar]");

      if (botonEliminar) {
        evento.stopPropagation();

        await eliminarPublicacion(
          botonEliminar.dataset.eliminar
        );

        return;
      }

      if (botonVecinos) {
        await navegarPublicacion(
          botonVecinos.dataset.vecinos
        );

        return;
      }

      if (tarjetaSeleccionada) {
        await navegarPublicacion(
          tarjetaSeleccionada.dataset.seleccionar
        );
      }
    });

    await cargarPublicaciones();
    await cargarRecientes();
  },
};
