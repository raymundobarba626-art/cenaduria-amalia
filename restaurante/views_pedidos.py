from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Sum
from django.db import transaction
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.utils.dateparse import parse_date

from .models import Pedido
from .views import administrador_required


# ==========================================
# TRANSICIONES PERMITIDAS
# ==========================================

TRANSICIONES = {

    "pendiente": [
        "confirmado",
        "cancelado"
    ],

    "confirmado": [
        "preparando",
        "cancelado"
    ],

    "preparando": [
        "listo",
        "cancelado"
    ],

    "listo": [
        "entregado",
        "cancelado"
    ],

    "entregado": [],

    "cancelado": [],

}


# ==========================================
# ADMINISTRAR PEDIDOS
# ==========================================

@administrador_required
def administrar_pedidos(request):

    pedidos = Pedido.objects.select_related(
        "cliente"
    ).order_by("-fecha")

    busqueda = request.GET.get(
        "q", ""
    ).strip()[:100]

    estado_actual = request.GET.get(
        "estado", ""
    ).strip()

    fecha_actual = request.GET.get(
        "fecha", ""
    ).strip()

    estados_validos = dict(Pedido.ESTADOS)


    # BUSCADOR

    if busqueda:

        filtro = (

            Q(nombre_cliente__icontains=busqueda) |
            Q(telefono__icontains=busqueda) |
            Q(cliente__username__icontains=busqueda)

        )

        numero = busqueda.lstrip("#")

        if numero.isdecimal() and len(numero) <= 9:

            filtro |= Q(pk=int(numero))

        pedidos = pedidos.filter(filtro)


    # FILTRO POR ESTADO

    if estado_actual in estados_validos:

        pedidos = pedidos.filter(
            estado=estado_actual
        )


    # FILTRO POR FECHA

    if fecha_actual:

        try:

            fecha = parse_date(fecha_actual)

            if fecha:

                pedidos = pedidos.filter(
                    fecha__date=fecha
                )

        except ValueError:

            fecha_actual = ""


    # ESTADÍSTICAS

    hoy = timezone.localdate()

    pedidos_hoy = Pedido.objects.filter(
        fecha__date=hoy
    )

    ventas_hoy = pedidos_hoy.filter(

        estado="entregado"

    ).aggregate(

        total=Sum("total")

    )["total"] or Decimal("0.00")


    # PAGINACIÓN

    paginador = Paginator(pedidos, 15)

    pagina = paginador.get_page(
        request.GET.get("page")
    )

    parametros = request.GET.copy()

    parametros.pop("page", None)


    contexto = {

        "pedidos": pagina,

        "estados": Pedido.ESTADOS,

        "busqueda": busqueda,

        "estado_actual": estado_actual,

        "fecha_actual": fecha_actual,

        "total_pedidos": Pedido.objects.count(),

        "total_hoy": pedidos_hoy.count(),

        "total_pendientes": Pedido.objects.filter(
            estado="pendiente"
        ).count(),

        "total_preparando": Pedido.objects.filter(
            estado="preparando"
        ).count(),

        "total_entregados": Pedido.objects.filter(
            estado="entregado"
        ).count(),

        "ventas_hoy": ventas_hoy,

        "parametros": parametros.urlencode(),

    }

    return render(

        request,

        "restaurante/administrar_pedidos.html",

        contexto

    )


# ==========================================
# CONSULTAR DETALLE DEL PEDIDO
# ==========================================

@administrador_required
def detalle_pedido_admin(request, pedido_id):

    pedido = get_object_or_404(

        Pedido.objects.select_related(
            "cliente"
        ).prefetch_related(
            "detalles"
        ),

        pk=pedido_id

    )

    estados_permitidos = TRANSICIONES.get(
        pedido.estado,
        []
    )

    opciones_estado = [

        (valor, etiqueta)

        for valor, etiqueta in Pedido.ESTADOS

        if valor in estados_permitidos

    ]

    return render(

        request,

        "restaurante/detalle_pedido_admin.html",

        {

            "pedido": pedido,

            "opciones_estado": opciones_estado

        }

    )


# ==========================================
# ACTUALIZAR ESTADO DEL PEDIDO
# ==========================================

@administrador_required
@require_POST
def cambiar_estado_pedido(request, pedido_id):

    nuevo_estado = request.POST.get(
        "estado",
        ""
    )

    estado_anterior = request.POST.get(
        "estado_anterior",
        ""
    )

    with transaction.atomic():

        pedido = get_object_or_404(

            Pedido.objects.select_for_update(),

            pk=pedido_id

        )

        if pedido.estado != estado_anterior:

            messages.warning(

                request,

                "El estado del pedido cambió. "
                "Revisa la información actualizada."

            )

            return redirect(
                "detalle_pedido_admin",
                pedido_id=pedido.id
            )

        estados_permitidos = TRANSICIONES.get(
            pedido.estado,
            []
        )

        if nuevo_estado not in estados_permitidos:

            messages.error(

                request,

                "No está permitido realizar "
                "ese cambio de estado."

            )

            return redirect(
                "detalle_pedido_admin",
                pedido_id=pedido.id
            )

        pedido.estado = nuevo_estado

        pedido.save(
            update_fields=[
                "estado",
                "actualizado"
            ]
        )

    messages.success(

        request,

        f"El pedido #{pedido.id} ahora está "
        f"{pedido.get_estado_display().lower()}."

    )

    return redirect(

        "detalle_pedido_admin",

        pedido_id=pedido.id

    )