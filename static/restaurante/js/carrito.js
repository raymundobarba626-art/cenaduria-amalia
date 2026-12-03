// ==========================================
// CENADURÍA AMALIA
// CARRITO DE COMPRAS
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    // CONTROL DE CANTIDADES

    const botones = document.querySelectorAll(
        "[data-cantidad]"
    );

    botones.forEach(function (boton) {

        boton.addEventListener("click", function () {

            const control = boton.closest(
                ".cantidad-control"
            );

            const input = control.querySelector(
                "input[name='cantidad']"
            );

            let cantidad = parseInt(input.value, 10) || 1;

            const cambio = parseInt(
                boton.dataset.cantidad,
                10
            );

            cantidad += cambio;

            if (cantidad < 1) {

                cantidad = 1;

            }

            if (cantidad > 99) {

                cantidad = 99;

            }

            input.value = cantidad;

        });

    });


    // EVITAR ENVÍOS REPETIDOS DESDE LA INTERFAZ

    const formulario = document.getElementById(
        "formCheckout"
    );

    const botonConfirmar = document.getElementById(
        "confirmarPedido"
    );

    if (formulario && botonConfirmar) {

        formulario.addEventListener("submit", function (evento) {

            if (botonConfirmar.disabled) {

                evento.preventDefault();

                return;

            }

            botonConfirmar.disabled = true;

            botonConfirmar.innerHTML =
                '<i class="fa-solid fa-spinner fa-spin"></i> ' +
                'Registrando pedido...';

        });

        window.addEventListener("pageshow", function () {

            botonConfirmar.disabled = false;

            botonConfirmar.innerHTML =
                '<i class="fa-solid fa-check"></i> Confirmar pedido';

        });

    }

    console.log("Carrito de Cenaduría Amalia iniciado.");

});