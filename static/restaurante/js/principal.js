// ==========================================
// CENADURÍA AMALIA
// JAVASCRIPT PRINCIPAL
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    // ======================================
    // MENÚ RESPONSIVO
    // ======================================

    const botonMenu = document.getElementById("menuMovil");

    const navegacion = document.getElementById("navegacion");

    function cerrarMenu() {

        if (!botonMenu || !navegacion) return;

        navegacion.classList.remove("abierto");

        botonMenu.setAttribute("aria-expanded", "false");

        botonMenu.innerHTML =
            '<i class="fa-solid fa-bars"></i>';

    }

    if (botonMenu && navegacion) {

        botonMenu.addEventListener("click", function () {

            const abierto = navegacion.classList.toggle(
                "abierto"
            );

            botonMenu.setAttribute(
                "aria-expanded",
                String(abierto)
            );

            botonMenu.innerHTML = abierto
                ? '<i class="fa-solid fa-xmark"></i>'
                : '<i class="fa-solid fa-bars"></i>';

        });

        navegacion.querySelectorAll("a").forEach(function (enlace) {

            enlace.addEventListener("click", cerrarMenu);

        });

        document.addEventListener("keydown", function (evento) {

            if (evento.key === "Escape") {

                cerrarMenu();

            }

        });

    }


    // ======================================
    // CERRAR NOTIFICACIONES
    // ======================================

    document.querySelectorAll(
        ".cerrar-notificacion"
    ).forEach(function (boton) {

        boton.addEventListener("click", function () {

            const notificacion = boton.closest(
                ".notificacion"
            );

            if (notificacion) {

                notificacion.remove();

            }

        });

    });


    // ======================================
    // IMÁGENES NO DISPONIBLES
    // ======================================

    document.querySelectorAll(
        "img.imagen-recurso"
    ).forEach(function (imagen) {

        function mostrarAlternativa() {

            const reemplazo = document.createElement("div");

            reemplazo.className = "imagen-no-disponible";

            reemplazo.setAttribute("role", "img");

            reemplazo.setAttribute(
                "aria-label",
                imagen.alt || "Imagen no disponible"
            );

            reemplazo.innerHTML =
                '<i class="fa-solid fa-bowl-food"></i>';

            imagen.replaceWith(reemplazo);

        }

        imagen.addEventListener(
            "error",
            mostrarAlternativa,
            { once: true }
        );

        if (imagen.complete && imagen.naturalWidth === 0) {

            mostrarAlternativa();

        }

    });

    console.log("Cenaduría Amalia: interfaz iniciada.");

});