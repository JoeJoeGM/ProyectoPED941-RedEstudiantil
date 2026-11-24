import { api } from "./api.js";

const routes = {
  login: () => import("./pages/login.js"),
  perfil: () => import("./pages/perfil.js"),
  muro: () => import("./pages/muro.js"),
  solicitudes: () => import("./pages/solicitudes.js"),
  notificaciones: () => import("./pages/notificaciones.js"),
  sugerencias: () => import("./pages/sugerencias.js"),
  directorio: () => import("./pages/directorio.js"),
  grupos: () => import("./pages/grupos.js"),
};

function getRoute() {
    return (location.hash.replace(/^#\/?/, "") || "login").split("?")[0];
}

async function render() {
  const id = getRoute();
  const token = localStorage.getItem("udb_token");

  if (!token && id !== "login") {
    location.hash = "#/login";
    return;
  }

  if (token && id === "login") {
    location.hash = "#/muro";
    return;
  }

  const loader = routes[id] || routes.login;
  const container = document.querySelector("#page");
  container.innerHTML = "";

  try {
    const page = await loader();

    if (!page.default?.render) {
      container.innerHTML = `
        <section class="page">
          <h1>${id}</h1>
          <p>En construcción.</p>
        </section>`;
    } else {
      await page.default.render(container, {
        api,
        navigate: (route) => { location.hash = `#/${route}`; },
        user: JSON.parse(localStorage.getItem("udb_user") || "null"),
      });
    }
  } catch (error) {
    console.error(error);
    container.innerHTML = `
      <section class="page">
        <h1>${id}</h1>
        <p>No se pudo cargar la página.</p>
      </section>`;
  }

  document.querySelectorAll("[data-nav]").forEach((el) => {
    el.classList.toggle("active", el.dataset.nav === id);
  });

  document.body.dataset.route = id;
}

document.querySelector("#logout").addEventListener("click", async () => {
  try {
    await api.post("/auth/logout");
  } catch {
    // La sesión local se limpia igual.
  }

  localStorage.removeItem("udb_token");
  localStorage.removeItem("udb_user");
  location.hash = "#/login";
});

document.querySelectorAll("[data-nav]").forEach((el) => {
  el.addEventListener("click", (event) => {
    event.preventDefault();
    const route = el.dataset.nav;

    if (location.hash === `#/${route}`) render();
    else location.hash = `#/${route}`;
  });
});

window.addEventListener("hashchange", render);
window.addEventListener("DOMContentLoaded", render);