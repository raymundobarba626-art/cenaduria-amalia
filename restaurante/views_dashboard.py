from datetime import timedelta
from decimal import Decimal

from django.shortcuts import render
from django.contrib.auth.models import User
from django.db.models import (
    Sum,
    Count,
    Avg,
    F,
    Q
)
from django.db.models.functions import TruncDate
from django.utils import timezone

from .models import (
    Producto,
    Categoria,
    Promocion,
    Pedido,
    DetallePedido,
    Opinion,
    Mensaje
)

from .views import administrador_required


# ==========================================
# DASHBOARD ADMINISTRATIVO
# ==========================================

@administrador_required
def dashboard(request):

    hoy = timezone.localdate()

    inicio_semana = hoy - timedelta(days=6)

    inicio_mes = hoy.replace(day=1)


    # ======================================
    # PEDIDOS
    # ======================================

    pedidos = Pedido.objects.all()

    pedidos_hoy = pedidos.filter(
        fecha__date=hoy
    )

    pedidos_entregados = pedidos.filter(
        estado="entregado"
    )

    total_pedidos = pedidos.count()

    total_hoy = pedidos_hoy.count()

    total_pendientes = pedidos.filter(
        estado="pendiente"
    ).count()

    total_proceso = pedidos.filter(
        estado__in=[
            "confirmado",
            "preparando",
            "listo"
        ]
    ).count()


    # ======================================
    # IMPORTES DE PEDIDOS ENTREGADOS
    # ======================================

    ventas_hoy = pedidos_entregados.filter(

        actualizado__date=hoy

    ).aggregate(

        total=Sum("total")

    )["total"] or Decimal("0.00")


    ventas_mes = pedidos_entregados.filter(

        actualizado__date__gte=inicio_mes,

        actualizado__date__lte=hoy

    ).aggregate(

        total=Sum("total")

    )["total"] or Decimal("0.00")


    ventas_totales = pedidos_entregados.aggregate(

        total=Sum("total")

    )["total"] or Decimal("0.00")


    # ======================================
    # CLIENTES
    # ======================================

    total_clientes = User.objects.filter(

        is_staff=False,

        is_superuser=False,

        is_active=True

    ).count()


    # ======================================
    # PLATILLOS Y CATEGORÍAS
    # ======================================

    total_productos = Producto.objects.count()

    productos_disponibles = Producto.objects.filter(

        disponible=True

    ).filter(

        Q(categoria__isnull=True) |
        Q(categoria__activa=True)

    ).count()

    total_categorias = Categoria.objects.filter(
        activa=True
    ).count()


    # ======================================
    # PROMOCIONES
    # ======================================

    total_promociones = Promocion.objects.filter(

        activa=True,

        fecha_inicio__lte=hoy

    ).filter(

        Q(fecha_fin__isnull=True) |
        Q(fecha_fin__gte=hoy)

    ).count()


    # ======================================
    # OPINIONES
    # ======================================

    opiniones = Opinion.objects.filter(
        visible=True
    )

    total_opiniones = opiniones.count()

    promedio = opiniones.aggregate(

        promedio=Avg("calificacion")

    )["promedio"]


    # ======================================
    # MENSAJES PENDIENTES
    # ======================================

    mensajes_pendientes = Mensaje.objects.filter(

        leido=False,

        remitente_id=F(
            "conversacion__cliente_id"
        )

    ).count()


    # ======================================
    # GRÁFICA DE ÚLTIMOS SIETE DÍAS
    # ======================================

    ventas_por_dia = pedidos_entregados.filter(

        actualizado__date__gte=inicio_semana,

        actualizado__date__lte=hoy

    ).annotate(

        dia=TruncDate("actualizado")

    ).values(

        "dia"

    ).annotate(

        importe=Sum("total")

    ).order_by("dia")


    mapa_ventas = {

        registro["dia"]: registro["importe"]

        for registro in ventas_por_dia

    }

    dias_grafica = []

    importes_grafica = []

    nombres_dias = [

        "Lun",
        "Mar",
        "Mié",
        "Jue",
        "Vie",
        "Sáb",
        "Dom"

    ]

    for numero in range(7):

        fecha = inicio_semana + timedelta(
            days=numero
        )

        etiqueta = (

            nombres_dias[fecha.weekday()]

            + " "

            + fecha.strftime("%d/%m")

        )

        dias_grafica.append(etiqueta)

        importe = mapa_ventas.get(
            fecha,
            Decimal("0.00")
        )

        importes_grafica.append(
            float(importe)
        )


    # ======================================
    # GRÁFICA DE ESTADOS
    # ======================================

    estados_registrados = pedidos.values(

        "estado"

    ).annotate(

        cantidad=Count("id")

    )

    mapa_estados = {

        item["estado"]: item["cantidad"]

        for item in estados_registrados

    }

    etiquetas_estados = []

    cantidades_estados = []

    for valor, etiqueta in Pedido.ESTADOS:

        etiquetas_estados.append(etiqueta)

        cantidades_estados.append(

            mapa_estados.get(valor, 0)

        )


    # ======================================
    # PLATILLOS MÁS SOLICITADOS
    # ======================================

    productos_populares = list(

        DetallePedido.objects.filter(

            pedido__estado="entregado",

            promocion__isnull=True

        ).values(

            "nombre_producto"

        ).annotate(

            unidades=Sum("cantidad"),

            importe=Sum(
                F("cantidad") *
                F("precio_unitario")
            )

        ).order_by("-unidades")[:5]

    )


    etiquetas_populares = [

        item["nombre_producto"]

        for item in productos_populares

    ]

    cantidades_populares = [

        item["unidades"]

        for item in productos_populares

    ]


    # ======================================
    # ÚLTIMOS PEDIDOS
    # ======================================

    ultimos_pedidos = pedidos.select_related(

        "cliente"

    ).order_by("-fecha")[:6]


    # ======================================
    # CONTEXTO DEL DASHBOARD
    # ======================================

    contexto = {

        "ventas_hoy": ventas_hoy,

        "ventas_mes": ventas_mes,

        "ventas_totales": ventas_totales,

        "total_pedidos": total_pedidos,

        "total_hoy": total_hoy,

        "total_pendientes": total_pendientes,

        "total_proceso": total_proceso,

        "total_clientes": total_clientes,

        "total_productos": total_productos,

        "productos_disponibles":
            productos_disponibles,

        "total_categorias": total_categorias,

        "total_promociones": total_promociones,

        "total_opiniones": total_opiniones,

        "promedio": promedio,

        "mensajes_pendientes":
            mensajes_pendientes,

        "ultimos_pedidos": ultimos_pedidos,

        "productos_populares":
            productos_populares,

        "dias_grafica": dias_grafica,

        "importes_grafica": importes_grafica,

        "etiquetas_estados": etiquetas_estados,

        "cantidades_estados": cantidades_estados,

        "etiquetas_populares":
            etiquetas_populares,

        "cantidades_populares":
            cantidades_populares,

    }

    return render(

        request,

        "restaurante/panel_administrador.html",

        contexto

    )