// ==========================================
// CENADURÍA AMALIA
// DASHBOARD Y GRÁFICAS
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    // ======================================
    // OBTENER DATOS DE DJANGO
    // ======================================

    function obtenerDatos(id) {

        const elemento = document.getElementById(id);

        if (!elemento) {

            return [];

        }

        try {

            return JSON.parse(elemento.textContent);

        } catch (error) {

            console.error(
                "No se pudieron leer los datos:",
                id
            );

            return [];

        }

    }


    const dias = obtenerDatos("datosDias");

    const importes = obtenerDatos("datosImportes");

    const estados = obtenerDatos("datosEstados");

    const cantidadesEstados = obtenerDatos(
        "datosCantidadesEstados"
    );

    const productos = obtenerDatos("datosProductos");

    const cantidadesProductos = obtenerDatos(
        "datosCantidadesProductos"
    );


    // ======================================
    // FORMATO DE MONEDA
    // ======================================

    const moneda = new Intl.NumberFormat("es-MX", {

        style: "currency",

        currency: "MXN",

        maximumFractionDigits: 2

    });


    // ======================================
    // TABLA ALTERNATIVA DE IMPORTES
    // ======================================

    const contenedorTabla = document.getElementById(
        "tablaVentas"
    );

    if (contenedorTabla) {

        const tabla = document.createElement("table");

        const encabezado = tabla.createTHead();

        const filaEncabezado = encabezado.insertRow();

        ["Fecha", "Importe"].forEach(function (titulo) {

            const celda = document.createElement("th");

            celda.textContent = titulo;

            celda.scope = "col";

            filaEncabezado.appendChild(celda);

        });

        const cuerpo = tabla.createTBody();

        dias.forEach(function (dia, indice) {

            const fila = cuerpo.insertRow();

            fila.insertCell().textContent = dia;

            fila.insertCell().textContent = moneda.format(
                importes[indice] || 0
            );

        });

        contenedorTabla.appendChild(tabla);

    }


    // ======================================
    // COMPROBAR CARGA DE CHART.JS
    // ======================================

    if (typeof Chart === "undefined") {

        document.querySelectorAll(
            ".grafica-contenedor"
        ).forEach(function (contenedor) {

            contenedor.classList.add("dashboard-error");

            contenedor.textContent =
                "No fue posible cargar la gráfica. " +
                "Comprueba tu conexión a Internet.";

        });

        return;

    }


    Chart.defaults.font.family =
        "Arial, Helvetica, sans-serif";

    Chart.defaults.color = "#78685b";


    // ======================================
    // GRÁFICA DE IMPORTES
    // ======================================

    const graficaVentas = document.getElementById(
        "graficaVentas"
    );

    if (graficaVentas) {

        new Chart(graficaVentas, {

            type: "bar",

            data: {

                labels: dias,

                datasets: [{

                    label: "Importe entregado",

                    data: importes,

                    backgroundColor: "#74151d",

                    hoverBackgroundColor: "#a33036",

                    borderRadius: 7,

                    borderSkipped: false,

                    maxBarThickness: 45

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {

                        display: false

                    },

                    tooltip: {

                        callbacks: {

                            label: function (contexto) {

                                return moneda.format(
                                    contexto.parsed.y
                                );

                            }

                        }

                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,

                        ticks: {

                            callback: function (valor) {

                                return moneda.format(valor);

                            }

                        },

                        grid: {

                            color: "#eee3d7"

                        }

                    },

                    x: {

                        grid: {

                            display: false

                        }

                    }

                }

            }

        });

    }


    // ======================================
    // GRÁFICA DE ESTADOS
    // ======================================

    const graficaEstados = document.getElementById(
        "graficaEstados"
    );

    const totalEstados = cantidadesEstados.reduce(

        function (total, cantidad) {

            return total + Number(cantidad);

        },

        0

    );

    if (graficaEstados && totalEstados > 0) {

        new Chart(graficaEstados, {

            type: "doughnut",

            data: {

                labels: estados,

                datasets: [{

                    data: cantidadesEstados,

                    backgroundColor: [

                        "#e5ad37",
                        "#4f83c7",
                        "#74151d",
                        "#65a65c",
                        "#398237",
                        "#a69b91"

                    ],

                    borderColor: "#ffffff",

                    borderWidth: 3,

                    hoverOffset: 5

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                cutout: "65%",

                plugins: {

                    legend: {

                        position: "bottom",

                        labels: {

                            usePointStyle: true,

                            padding: 15,

                            font: {

                                size: 11

                            }

                        }

                    },

                    tooltip: {

                        callbacks: {

                            label: function (contexto) {

                                const cantidad = contexto.raw;

                                const porcentaje = (

                                    cantidad /
                                    totalEstados *
                                    100

                                ).toFixed(1);

                                return contexto.label +
                                    ": " + cantidad +
                                    " (" + porcentaje + "%)";

                            }

                        }

                    }

                }

            }

        });

    } else if (graficaEstados) {

        graficaEstados.parentElement.hidden = true;

        const mensaje = document.getElementById(
            "estadosVacios"
        );

        if (mensaje) {

            mensaje.hidden = false;

        }

    }


    // ======================================
    // PLATILLOS MÁS SOLICITADOS
    // ======================================

    const graficaPopulares = document.getElementById(
        "graficaPopulares"
    );

    if (graficaPopulares && productos.length) {

        new Chart(graficaPopulares, {

            type: "bar",

            data: {

                labels: productos,

                datasets: [{

                    label: "Unidades entregadas",

                    data: cantidadesProductos,

                    backgroundColor: [

                        "#74151d",
                        "#a33036",
                        "#c77c32",
                        "#e0ab42",
                        "#398237"

                    ],

                    borderRadius: 6,

                    borderSkipped: false,

                    maxBarThickness: 35

                }]

            },

            options: {

                indexAxis: "y",

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {

                        display: false

                    }

                },

                scales: {

                    x: {

                        beginAtZero: true,

                        ticks: {

                            precision: 0

                        },

                        grid: {

                            color: "#eee3d7"

                        }

                    },

                    y: {

                        grid: {

                            display: false

                        }

                    }

                }

            }

        });

    }


    console.log(
        "Dashboard de Cenaduría Amalia iniciado."
    );

});