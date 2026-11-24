function escapeHtml(valor) {
  return String(valor ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

export default {
  id: "solicitudes",
  title: "Solicitudes",

  async render(container, ctx) {
    container.innerHTML = `
      <section class="page">
        <h1>Solicitudes de amistad</h1>

        <form id="form-solicitud">
          <label for="carnet-receptor">
            Enviar solicitud de amistad
          </label>

          <input
            type="text"
            id="carnet-receptor"
            placeholder="Ingresa el carnet del estudiante"
            required
          >

          <button type="submit">Enviar solicitud</button>
        </form>

        <p id="mensaje-solicitud"></p>

        <hr>

        <h2>Solicitudes recibidas</h2>
        <div id="lista-solicitudes">
          <p>Cargando solicitudes...</p>
        </div>
      </section>
    `;

    const formulario = container.querySelector("#form-solicitud");
    const inputCarnet = container.querySelector("#carnet-receptor");
    const mensaje = container.querySelector("#mensaje-solicitud");
    const lista = container.querySelector("#lista-solicitudes");

    async function cargarSolicitudes() {
      try {
        const solicitudes = await ctx.api.get("/solicitudes/pendientes");

        if (!solicitudes.length) {
          lista.innerHTML = "<p>No tienes solicitudes pendientes.</p>";
          return;
        }

        lista.innerHTML = solicitudes.map(solicitud => `
          <article class="solicitud-card">
            <h3>${escapeHtml(solicitud.emisor)}</h3>
            <p>Quiere agregarte como amigo.</p>

            <button
              class="aceptar"
              data-emisor="${escapeHtml(solicitud.emisor)}">
              Aceptar
            </button>

            <button
              class="rechazar"
              data-emisor="${escapeHtml(solicitud.emisor)}">
              Rechazar
            </button>
          </article>
        `).join("");

        lista.querySelectorAll(".aceptar").forEach(button => {
          button.addEventListener("click", () =>
            responder(button.dataset.emisor, "aceptar")
          );
        });

        lista.querySelectorAll(".rechazar").forEach(button => {
          button.addEventListener("click", () =>
            responder(button.dataset.emisor, "rechazar")
          );
        });

      } catch (error) {
        lista.innerHTML = `
          <p class="error">${escapeHtml(error.message)}</p>
        `;
      }
    }

    formulario.addEventListener("submit", async (event) => {
      event.preventDefault();

      const receptor = inputCarnet.value.trim();

      if (!receptor) {
        mensaje.textContent = "Ingresa un carnet.";
        return;
      }

      try {
        await ctx.api.post("/solicitudes", { receptor });

        mensaje.textContent = "¡Solicitud enviada correctamente!";
        mensaje.className = "success";

    formulario.reset();
    await cargarSolicitudes();

  } catch (error) {
    mensaje.textContent = error.message;
    mensaje.className = "error";
  }
});

async function responder(emisor, accion) {
  try {
    await ctx.api.post(`/solicitudes/${accion}`, { emisor });
    await cargarSolicitudes();
  } catch (error) {
    alert(error.message);
  }
}

await cargarSolicitudes();

},
};