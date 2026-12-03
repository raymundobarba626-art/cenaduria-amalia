// ==========================================
// CENADURÍA AMALIA
// CHAT CLIENTE Y ADMINISTRADOR
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    async function consultar(url, opciones = {}) {

        const respuesta = await fetch(url, {
            credentials: "same-origin",
            cache: "no-store",
            ...opciones
        });

        if (!respuesta.ok) {

            let mensaje = "No se pudo completar la solicitud.";

            try {

                const datos = await respuesta.json();

                mensaje = datos.error || mensaje;

            } catch (error) {

                if (respuesta.status === 403) {
                    mensaje = "La sesión no tiene permisos.";
                }

            }

            throw new Error(mensaje);

        }

        return respuesta.json();

    }


    function enviarDatos(url, formulario, datos) {

        const token = formulario.querySelector(
            "[name='csrfmiddlewaretoken']"
        ).value;

        return consultar(url, {

            method: "POST",

            headers: {
                "X-CSRFToken": token
            },

            body: new URLSearchParams(datos)

        });

    }


    function mostrarMensajes(contenedor, mensajes, bienvenida) {

        const firma = JSON.stringify(mensajes);

        if (contenedor.dataset.firma === firma) {

            return;

        }

        const cercaDelFinal = (

            contenedor.scrollHeight -
            contenedor.scrollTop -
            contenedor.clientHeight < 80

        );

        const primeraCarga = !contenedor.dataset.firma;

        contenedor.dataset.firma = firma;

        contenedor.replaceChildren();

        if (!mensajes.length) {

            const aviso = document.createElement("div");

            aviso.className = "chat-bienvenida";

            aviso.textContent = bienvenida;

            contenedor.appendChild(aviso);

            return;

        }

        mensajes.forEach(function (mensaje) {

            const burbuja = document.createElement("div");

            burbuja.className = "chat-mensaje " + (

                mensaje.propio ? "enviado" : "recibido"

            );

            const contenido = document.createElement("p");

            contenido.textContent = mensaje.contenido;

            const fecha = document.createElement("span");

            fecha.className = "chat-mensaje-fecha";

            fecha.textContent = mensaje.fecha;

            if (mensaje.propio) {

                fecha.textContent += mensaje.leido
                    ? " ✓✓"
                    : " ✓";

            }

            burbuja.append(contenido, fecha);

            contenedor.appendChild(burbuja);

        });

        if (primeraCarga || cercaDelFinal) {

            contenedor.scrollTop = contenedor.scrollHeight;

        }

    }


    // ======================================
    // CHAT DEL CLIENTE
    // ======================================

    const widget = document.getElementById("chatWidget");

    if (widget) {

        const abrir = document.getElementById("abrirChat");
        const cerrar = document.getElementById("cerrarChat");

        const ventana = document.getElementById("ventanaChat");

        const invitacion = document.getElementById("chatInvitacion");

        const contador = document.getElementById("contadorChat");

        const autenticado = (
            widget.dataset.autenticado === "true"
        );

        const formulario = document.getElementById("chatFormulario");

        const input = document.getElementById("chatContenido");

        const mensajes = document.getElementById("chatMensajes");

        const avisoError = document.getElementById("chatError");

        let cargando = false;


        function abrirVentana() {

            ventana.hidden = false;

            invitacion.hidden = true;

            abrir.setAttribute("aria-expanded", "true");

            if (autenticado) {

                cargarChat();

                input.focus();

            }

        }


        function cerrarVentana() {

            ventana.hidden = true;

            abrir.setAttribute("aria-expanded", "false");

        }


        abrir.addEventListener("click", function () {

            if (ventana.hidden) {

                abrirVentana();

            } else {

                cerrarVentana();

            }

        });


        cerrar.addEventListener("click", cerrarVentana);


        document.addEventListener("keydown", function (evento) {

            if (evento.key === "Escape" && !ventana.hidden) {

                cerrarVentana();

            }

        });


        async function cargarChat() {

            if (
                !autenticado ||
                ventana.hidden ||
                document.hidden ||
                cargando
            ) {

                return;

            }

            cargando = true;

            try {

                const datos = await consultar(
                    widget.dataset.mensajes
                );

                mostrarMensajes(

                    mensajes,

                    datos.mensajes,

                    "¡Hola! Bienvenido a Cenaduría Amalia. ¿En qué podemos ayudarte?"

                );

                input.disabled = !datos.activa;

                formulario.querySelector(
                    "button"
                ).disabled = !datos.activa;

                if (!ventana.hidden && !document.hidden) {

                    const ultimo = datos.mensajes.at(-1);

                    if (ultimo) {

                        await enviarDatos(

                            widget.dataset.leer,

                            formulario,

                            {ultimo_id: ultimo.id}

                        );

                    }

                    contador.hidden = true;

                }

                avisoError.textContent = datos.activa
                    ? ""
                    : "Esta conversación está cerrada.";

            } catch (error) {

                avisoError.textContent = error.message;

            } finally {

                cargando = false;

            }

        }


        async function cargarNotificaciones() {

            if (!autenticado || document.hidden) return;

            try {

                const datos = await consultar(
                    widget.dataset.noLeidos
                );

                contador.textContent = datos.cantidad;

                contador.hidden = datos.cantidad === 0;

            } catch (error) {

                console.warn(error.message);

            }

        }


        if (autenticado && formulario) {

            formulario.addEventListener(
                "submit",
                async function (evento) {

                    evento.preventDefault();

                    const contenido = input.value.trim();

                    if (!contenido) return;

                    const boton = formulario.querySelector("button");

                    if (boton.disabled) return;

                    boton.disabled = true;

                    input.disabled = true;

                    try {

                        await enviarDatos(

                            widget.dataset.enviar,

                            formulario,

                            {contenido: contenido}

                        );

                        input.value = "";

                        await cargarChat();

                        mensajes.scrollTop = mensajes.scrollHeight;

                        avisoError.textContent = "";

                    } catch (error) {

                        avisoError.textContent = error.message;

                    } finally {

                        boton.disabled = false;

                        input.disabled = false;

                        input.focus();

                    }

                }
            );


            cargarNotificaciones();

            setInterval(function () {

                if (ventana.hidden) {

                    cargarNotificaciones();

                } else {

                    cargarChat();

                }

            }, 3000);

        }

    }

        // ======================================
    // NOTIFICACIONES DEL ADMINISTRADOR
    // ======================================

    const notificacionAdmin = document.getElementById(
        "contadorMensajesAdmin"
    );

    const adminChat = document.getElementById(
        "adminChat"
    );

    let conversacionActual = null;

    let cargandoAdmin = false;


    function construirUrl(plantilla, id) {

        return plantilla.replace(
            "/0/",
            "/" + id + "/"
        );

    }


    function actualizarContador(cantidad) {

        if (!notificacionAdmin) return;

        notificacionAdmin.textContent = cantidad;

        notificacionAdmin.hidden = cantidad === 0;

    }


    async function actualizarNotificacionesAdmin() {

        if (document.hidden) return;

        const url = adminChat

            ? adminChat.dataset.notificaciones

            : notificacionAdmin?.dataset.url;

        if (!url) return;

        try {

            const datos = await consultar(url);

            actualizarContador(datos.cantidad);

            if (adminChat) {

                dibujarConversaciones(
                    datos.conversaciones
                );

            }

        } catch (error) {

            console.warn(error.message);

        }

    }


    function dibujarConversaciones(conversaciones) {

        const lista = document.getElementById(
            "listaConversaciones"
        );

        if (!lista) return;

        lista.replaceChildren();

        if (!conversaciones.length) {

            const aviso = document.createElement("div");

            aviso.className = "chat-lista-vacia";

            aviso.textContent = "Todavía no tienes conversaciones.";

            lista.appendChild(aviso);

            return;

        }


        conversaciones.forEach(function (conversacion) {

            const boton = document.createElement("button");

            boton.type = "button";

            boton.className = "chat-contacto";

            boton.dataset.conversacion = conversacion.id;

            if (conversacionActual === conversacion.id) {

                boton.classList.add("activo");

            }

            const avatar = document.createElement("div");

            avatar.className = "chat-contacto-avatar";

            avatar.innerHTML =
                '<i class="fa-regular fa-user"></i>';

            const info = document.createElement("div");

            info.className = "chat-contacto-info";

            const nombre = document.createElement("strong");

            nombre.textContent = conversacion.cliente;

            const detalle = document.createElement("small");

            detalle.textContent = conversacion.activa
                ? "Conversación"
                : "Conversación cerrada";

            info.append(nombre, detalle);

            boton.append(avatar, info);

            if (conversacion.pendientes > 0) {

                const pendientes = document.createElement("span");

                pendientes.className = "chat-pendientes";

                pendientes.textContent = conversacion.pendientes;

                boton.appendChild(pendientes);

            }

            lista.appendChild(boton);

        });

    }


    // ======================================
    // CHAT DEL ADMINISTRADOR
    // ======================================

    if (adminChat) {

        const lista = document.getElementById(
            "listaConversaciones"
        );

        const mensajesAdmin = document.getElementById(
            "adminChatMensajes"
        );

        const nombreCliente = document.getElementById(
            "adminChatCliente"
        );

        const formularioAdmin = document.getElementById(
            "adminChatFormulario"
        );

        const inputAdmin = document.getElementById(
            "adminChatContenido"
        );

        const botonEnviar = document.getElementById(
            "adminChatEnviar"
        );

        const errorAdmin = document.getElementById(
            "adminChatError"
        );


        async function cargarMensajesAdmin() {

            if (
                conversacionActual === null ||
                cargandoAdmin ||
                document.hidden
            ) {

                return;

            }

            cargandoAdmin = true;

            const idConsultado = conversacionActual;

            try {

                const datos = await consultar(

                    construirUrl(
                        adminChat.dataset.mensajes,
                        idConsultado
                    )

                );

                if (conversacionActual !== idConsultado) {

                    return;

                }

                nombreCliente.textContent = datos.cliente;

                inputAdmin.disabled = !datos.activa;

                botonEnviar.disabled = !datos.activa;

                mostrarMensajes(

                    mensajesAdmin,

                    datos.mensajes,

                    "Todavía no hay mensajes."

                );

                const ultimo = datos.mensajes.at(-1);

                if (ultimo && !document.hidden) {

                    await enviarDatos(

                        construirUrl(
                            adminChat.dataset.leer,
                            idConsultado
                        ),

                        formularioAdmin,

                        {ultimo_id: ultimo.id}

                    );

                }

                errorAdmin.textContent = "";

            } catch (error) {

                errorAdmin.textContent = error.message;

            } finally {

                cargandoAdmin = false;

                if (conversacionActual !== idConsultado) {

                    cargarMensajesAdmin();

                }

            }

        }


        lista.addEventListener("click", function (evento) {

            const boton = evento.target.closest(
                "[data-conversacion]"
            );

            if (!boton) return;

            conversacionActual = Number(
                boton.dataset.conversacion
            );

            mensajesAdmin.dataset.firma = "";

            mensajesAdmin.replaceChildren();

            inputAdmin.value = "";

            inputAdmin.disabled = true;

            botonEnviar.disabled = true;

            lista.querySelectorAll(
                ".chat-contacto"
            ).forEach(function (elemento) {

                elemento.classList.remove("activo");

            });

            boton.classList.add("activo");

            cargarMensajesAdmin();

        });


        formularioAdmin.addEventListener(
            "submit",
            async function (evento) {

                evento.preventDefault();

                if (conversacionActual === null) return;

                const contenido = inputAdmin.value.trim();

                if (!contenido || botonEnviar.disabled) return;

                const idEnvio = conversacionActual;

                botonEnviar.disabled = true;

                inputAdmin.disabled = true;

                try {

                    await enviarDatos(

                        construirUrl(
                            adminChat.dataset.enviar,
                            idEnvio
                        ),

                        formularioAdmin,

                        {contenido: contenido}

                    );

                    if (conversacionActual === idEnvio) {

                        inputAdmin.value = "";

                        await cargarMensajesAdmin();

                        mensajesAdmin.scrollTop =
                            mensajesAdmin.scrollHeight;

                        errorAdmin.textContent = "";

                    }

                } catch (error) {

                    errorAdmin.textContent = error.message;

                } finally {

                    if (conversacionActual === idEnvio) {

                        botonEnviar.disabled = false;

                        inputAdmin.disabled = false;

                        inputAdmin.focus();

                    }

                }

            }

        );


        setInterval(cargarMensajesAdmin, 3000);

    }


    if (notificacionAdmin || adminChat) {

        actualizarNotificacionesAdmin();

        setInterval(
            actualizarNotificacionesAdmin,
            3000
        );

    }

    console.log("Chat de Cenaduría Amalia iniciado.");

});