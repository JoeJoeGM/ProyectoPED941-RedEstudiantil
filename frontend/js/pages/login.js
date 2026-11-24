export default {
  id: "login",
  title: "Iniciar sesión",
  async render(container, ctx) {
    container.innerHTML = `
      <section class="page">
        <h1>Red Estudiantil UDB</h1>
        <p>Ingresa con tu carnet y contraseña.</p>

        <form id="login-form">
          <label>
            Carnet
            <input name="carnet" autocomplete="username" required>
          </label>

          <label>
            Contraseña
            <input name="password" type="password"
                   autocomplete="current-password" required>
          </label>

          <p id="login-error" hidden></p>
          <button type="submit">Entrar</button>
        </form>

        <p>Demo: GM251189 / 123456</p>
      </section>
    `;

    const form = container.querySelector("#login-form");
    const error = container.querySelector("#login-error");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      error.hidden = true;

      const data = new FormData(form);
      const carnet = String(data.get("carnet") || "").trim();
      const password = String(data.get("password") || "");

      try {
        const sesion = await ctx.api.post("/auth/login", {
          carnet,
          password,
        });

        localStorage.setItem("udb_token", sesion.token);
        localStorage.setItem("udb_user", JSON.stringify(sesion.estudiante));
        ctx.navigate("muro");
      } catch (err) {
        error.textContent = err.message;
        error.hidden = false;
      }
    });
  },
};