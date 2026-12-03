// ==========================================
// CENADURÍA AMALIA
// LOGIN Y REGISTRO
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    // MOSTRAR Y OCULTAR CONTRASEÑAS

    const botonesPassword = document.querySelectorAll(
        "[data-password]"
    );

    botonesPassword.forEach(function (boton) {

        boton.addEventListener("click", function () {

            const campo = document.getElementById(
                boton.dataset.password
            );

            if (!campo) return;

            const mostrar = campo.type === "password";

            campo.type = mostrar
                ? "text"
                : "password";

            boton.innerHTML = mostrar
                ? '<i class="fa-regular fa-eye-slash"></i>'
                : '<i class="fa-regular fa-eye"></i>';

            boton.setAttribute(
                "aria-label",
                mostrar
                    ? "Ocultar contraseña"
                    : "Mostrar contraseña"
            );

        });

    });


    // VALIDAR CONTRASEÑAS DEL REGISTRO

    const formulario = document.getElementById(
        "formRegistro"
    );

    const password = document.getElementById(
        "password"
    );

    const confirmar = document.getElementById(
        "confirmar"
    );

    const mensaje = document.getElementById(
        "errorPassword"
    );


    function validarPassword() {

        if (!password || !confirmar || !mensaje) {

            return true;

        }

        confirmar.setCustomValidity("");

        mensaje.classList.remove("correcto");

        if (!confirmar.value) {

            mensaje.textContent = "";

            return false;

        }

        if (password.value.length < 8) {

            mensaje.textContent =
                "Utiliza al menos ocho caracteres.";

            confirmar.setCustomValidity(
                "La contraseña debe tener al menos ocho caracteres."
            );

            return false;

        }

        if (password.value !== confirmar.value) {

            mensaje.textContent =
                "Las contraseñas no coinciden.";

            confirmar.setCustomValidity(
                "Las contraseñas no coinciden."
            );

            return false;

        }

        mensaje.textContent =
            "Las contraseñas coinciden correctamente.";

        mensaje.classList.add("correcto");

        return true;

    }


    if (formulario && password && confirmar) {

        password.addEventListener(
            "input",
            validarPassword
        );

        confirmar.addEventListener(
            "input",
            validarPassword
        );

        formulario.addEventListener(
            "submit",
            function (evento) {

                if (!validarPassword()) {

                    evento.preventDefault();

                    confirmar.reportValidity();

                    confirmar.focus();

                }

            }
        );

    }

    console.log(
        "Sistema de cuentas de Cenaduría Amalia iniciado."
    );

});