function escapeHtml(text) {
    return String(text ?? "").replace(/[&<>"']/g, (char) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

export default {
    async render(container, ctx) {
        container.innerHTML = `
            <h1>Mis notificaciones</h1>
            <p id="cantidad">Cargando...</p>
            <div id="lista-notificaciones"></div>
            <button id="actualizar">Actualizar</button>
        `;

        const cantidad = container.querySelector("#cantidad");
        const lista = container.querySelector("#lista-notificaciones");
        const actualizar = container.querySelector("#actualizar");

        async function cargar() {
            cantidad.textContent = "Cargando notificaciones...";
            lista.innerHTML = "";

            try {
                const [notificaciones, total] = await Promise.all([
                    ctx.api.get("/notificaciones"),
                    ctx.api.get("/notificaciones/cantidad")
                ]);

                cantidad.textContent =
                    `Notificaciones pendientes: ${total.cantidad}`;

                if (!notificaciones.length) {
                    lista.innerHTML = "<p>No tienes notificaciones.</p>";
                    return;
                }

                lista.innerHTML = notificaciones.map(n => `
                    <article class="card">
                        <h3>${escapeHtml(n.tipo)}</h3>
                        <p>${escapeHtml(n.mensaje)}</p>
                        <small>${escapeHtml(
                            new Date(n.fecha).toLocaleString()
                        )}</small>
                    </article>
                `).join("");

            } catch (error) {
                cantidad.textContent =
                    "No se pudieron cargar las notificaciones.";
                console.error(error);
            }
        }

        actualizar.addEventListener("click", cargar);

        await cargar();
    }
};