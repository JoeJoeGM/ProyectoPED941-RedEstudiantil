function escapeHtml(valor) {
  return String(valor ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

export default {
  id: "perfil",
  title: "Mi perfil",
  async render(container, ctx) {
    container.innerHTML = "<p>Cargando perfil...</p>";

    let estudiante;

    try {
      estudiante = await ctx.api.get("/auth/me");
    } catch (error) {
      container.innerHTML = `
        <section class="page">
          <h1>Mi perfil</h1>
          <p>${escapeHtml(error.message)}</p>
        </section>`;
      return;
    }

    container.innerHTML = `
      <section class="page">
        <h1>Mi perfil</h1>
        <p>${escapeHtml(estudiante.carnet)}</p>

        <form id="perfil-form">
          <label>
            Nombre
            <input name="nombre"
                   value="${escapeHtml(estudiante.nombre)}" required>
          </label>

          <label>
            Carrera
            <input name="carrera"
                   value="${escapeHtml(estudiante.carrera)}" required>
          </label>

          <label>
            Correo
            <input name="correo" type="email"
                   value="${escapeHtml(estudiante.correo)}">
          </label>

          <label>
            Ciclo
            <input name="ciclo" value="${escapeHtml(estudiante.ciclo)}">
          </label>

          <label>
            Materias (separadas por coma)
            <input name="materias"
                   value="${escapeHtml(estudiante.materias.join(", "))}">
          </label>

          <p id="perfil-msg" hidden></p>
          <button type="submit">Guardar cambios</button>
        </form>
      </section>
    `;

    const form = container.querySelector("#perfil-form");
    const mensaje = container.querySelector("#perfil-msg");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      mensaje.hidden = true;

      const data = new FormData(form);
      const body = {
        nombre: String(data.get("nombre") || "").trim(),
        carrera: String(data.get("carrera") || "").trim(),
        correo: String(data.get("correo") || "").trim(),
        ciclo: String(data.get("ciclo") || "").trim(),
        materias: String(data.get("materias") || "")
          .split(",")
          .map((materia) => materia.trim())
          .filter(Boolean),
      };

      try {
        const actualizado = await ctx.api.patch(
          `/estudiantes/${estudiante.carnet}`,
          body,
        );

        estudiante = actualizado;
        localStorage.setItem("udb_user", JSON.stringify(actualizado));
        mensaje.textContent = "Perfil actualizado.";
        mensaje.className = "ok";
        mensaje.hidden = false;
      } catch (error) {
        mensaje.textContent = error.message;
        mensaje.className = "error";
        mensaje.hidden = false;
      }
    });
  },
};