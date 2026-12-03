from decimal import Decimal

from django import forms
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import Q
from django.core.exceptions import PermissionDenied

from .models import (
    Producto,
    Promocion,
    Pedido,
    DetallePedido,
    PerfilCliente
)


# ==========================================
# CONFIGURACIÓN DEL CARRITO
# ==========================================

MAX_CANTIDAD = 99


def obtener_carrito(request):

    carrito = request.session.get("carrito", {})

    if not isinstance(carrito, dict):
        carrito = {}

    return carrito


def guardar_carrito(request, carrito):

    request.session["carrito"] = carrito

    request.session.modified = True


def comprobar_cliente(request):

    if request.user.is_authenticated and request.user.is_staff:

        raise PermissionDenied


# ==========================================
# CONSULTAR PRODUCTOS Y PROMOCIONES
# ==========================================

def obtener_articulo(tipo, articulo_id, bloquear=False):

    if tipo == "producto":

        productos = Producto.objects.filter(
            disponible=True
        ).filter(
            Q(categoria__isnull=True) |
            Q(categoria__activa=True)
        )

        if bloquear:
            productos = productos.select_for_update()

        return productos.filter(pk=articulo_id).first()

    if tipo == "promocion":

        promociones = Promocion.objects.all()

        if bloquear:
            promociones = promociones.select_for_update()

        promocion = promociones.filter(
            pk=articulo_id
        ).first()

        if not promocion or not promocion.vigente:
            return None

        productos = promocion.productos.all()

        if bloquear:
            productos = productos.select_for_update()

        incluidos = list(productos)

        if not incluidos:
            return None

        for producto in incluidos:

            if not producto.disponible:
                return None

            if producto.categoria and not producto.categoria.activa:
                return None

        return promocion

    return None


# ==========================================
# CALCULAR EL CONTENIDO DEL CARRITO
# ==========================================

def calcular_carrito(request, bloquear=False):

    carrito = obtener_carrito(request)

    articulos = []

    invalidos = []

    total = Decimal("0.00")

    total_cantidad = 0

    for clave, cantidad in carrito.items():

        try:

            tipo, articulo_id = clave.split(":", 1)

            articulo_id = int(articulo_id)

            cantidad = int(cantidad)

        except (ValueError, TypeError, AttributeError):

            invalidos.append(clave)

            continue

        if cantidad < 1 or cantidad > MAX_CANTIDAD:

            invalidos.append(clave)

            continue

        articulo = obtener_articulo(
            tipo,
            articulo_id,
            bloquear=bloquear
        )

        if articulo is None:

            invalidos.append(clave)

            continue

        subtotal = articulo.precio * cantidad

        articulos.append({

            "clave": clave,
            "id": articulo.id,
            "tipo": tipo,
            "nombre": articulo.nombre,
            "imagen": articulo.imagen,
            "precio": articulo.precio,
            "cantidad": cantidad,
            "subtotal": subtotal,
            "articulo": articulo,

        })

        total += subtotal

        total_cantidad += cantidad

    return {
        "articulos": articulos,
        "total": total,
        "total_cantidad": total_cantidad,
        "invalidos": invalidos,
    }


# ==========================================
# MOSTRAR CARRITO
# ==========================================

def carrito(request):

    comprobar_cliente(request)

    datos = calcular_carrito(request)

    if datos["invalidos"]:

        carrito_actual = obtener_carrito(request)

        for clave in datos["invalidos"]:

            carrito_actual.pop(clave, None)

        guardar_carrito(request, carrito_actual)

        messages.warning(
            request,
            "Algunos artículos dejaron de estar disponibles "
            "y se retiraron de tu carrito."
        )

    return render(
        request,
        "restaurante/carrito.html",
        datos
    )


# ==========================================
# AGREGAR AL CARRITO
# ==========================================

@require_POST
def agregar_carrito(request, tipo, articulo_id):

    comprobar_cliente(request)

    articulo = obtener_articulo(tipo, articulo_id)

    if articulo is None:

        messages.error(
            request,
            "Este artículo no está disponible."
        )

        return redirect("carrito")

    carrito_actual = obtener_carrito(request)

    clave = f"{tipo}:{articulo_id}"

    cantidad = int(carrito_actual.get(clave, 0))

    if cantidad >= MAX_CANTIDAD:

        messages.warning(
            request,
            "Alcanzaste la cantidad máxima permitida."
        )

    else:

        carrito_actual[clave] = cantidad + 1

        guardar_carrito(request, carrito_actual)

        messages.success(
            request,
            f"{articulo.nombre} se agregó a tu carrito."
        )

    if tipo == "promocion":

        return redirect("promociones")

    return redirect("menu")


# ==========================================
# ACTUALIZAR CANTIDADES
# ==========================================

@require_POST
def actualizar_carrito(request, tipo, articulo_id):

    comprobar_cliente(request)

    carrito_actual = obtener_carrito(request)

    clave = f"{tipo}:{articulo_id}"

    if clave not in carrito_actual:

        return redirect("carrito")

    try:

        cantidad = int(
            request.POST.get("cantidad", "1")
        )

        if not 1 <= cantidad <= MAX_CANTIDAD:

            raise ValueError

    except (ValueError, TypeError):

        messages.error(
            request,
            "Introduce una cantidad entre 1 y 99."
        )

        return redirect("carrito")

    if obtener_articulo(tipo, articulo_id) is None:

        carrito_actual.pop(clave, None)

        messages.warning(
            request,
            "El artículo ya no está disponible."
        )

    else:

        carrito_actual[clave] = cantidad

        messages.success(
            request,
            "Cantidad actualizada."
        )

    guardar_carrito(request, carrito_actual)

    return redirect("carrito")


# ==========================================
# ELIMINAR DEL CARRITO
# ==========================================

@require_POST
def eliminar_carrito(request, tipo, articulo_id):

    comprobar_cliente(request)

    carrito_actual = obtener_carrito(request)

    clave = f"{tipo}:{articulo_id}"

    carrito_actual.pop(clave, None)

    guardar_carrito(request, carrito_actual)

    messages.success(
        request,
        "Artículo eliminado del carrito."
    )

    return redirect("carrito")


# ==========================================
# VACIAR CARRITO
# ==========================================

@require_POST
def vaciar_carrito(request):

    comprobar_cliente(request)

    guardar_carrito(request, {})

    messages.success(
        request,
        "Tu carrito está vacío."
    )

    return redirect("carrito")


# ==========================================
# FORMULARIO PARA CONFIRMAR PEDIDO
# ==========================================

class CheckoutForm(forms.Form):

    nombre_cliente = forms.CharField(
        max_length=150,
        label="Nombre completo"
    )

    telefono = forms.RegexField(
        regex=r"^[0-9]{10}$",
        max_length=10,
        label="Teléfono",
        error_messages={
            "invalid": "Introduce un teléfono de 10 dígitos."
        }
    )

    tipo_pedido = forms.ChoiceField(

        label="Tipo de pedido",

        choices=[
            ("recoger", "Recoger en el establecimiento"),
            ("local", "Comer en el establecimiento"),
        ]

    )

    notas = forms.CharField(

        required=False,
        max_length=500,
        label="Indicaciones adicionales",

        widget=forms.Textarea(attrs={
            "rows": 4,
            "placeholder": "Ej. Sin cebolla o sin picante"
        })

    )


# ==========================================
# CONFIRMAR PEDIDO
# ==========================================

@login_required(login_url="login")
def checkout(request):

    comprobar_cliente(request)

    datos = calcular_carrito(request)

    if datos["invalidos"]:

        messages.warning(
            request,
            "La disponibilidad del menú cambió. "
            "Revisa tu carrito antes de continuar."
        )

        return redirect("carrito")

    if not datos["articulos"]:

        messages.warning(
            request,
            "Agrega productos antes de realizar un pedido."
        )

        return redirect("menu")

    perfil = PerfilCliente.objects.filter(
        usuario=request.user
    ).first()

    form = CheckoutForm(initial={

        "nombre_cliente":
            request.user.get_full_name() or request.user.username,

        "telefono":
            perfil.telefono if perfil else "",

    })

    if request.method == "POST":

        form = CheckoutForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                datos_actuales = calcular_carrito(
                    request,
                    bloquear=True
                )

                if (
                    not datos_actuales["articulos"]
                    or datos_actuales["invalidos"]
                ):

                    messages.error(
                        request,
                        "La disponibilidad cambió. Revisa tu carrito."
                    )

                    return redirect("carrito")

                pedido = Pedido.objects.create(

                    cliente=request.user,

                    nombre_cliente=form.cleaned_data[
                        "nombre_cliente"
                    ],

                    telefono=form.cleaned_data[
                        "telefono"
                    ],

                    tipo_pedido=form.cleaned_data[
                        "tipo_pedido"
                    ],

                    notas=form.cleaned_data["notas"],

                    estado="pendiente",

                    total=datos_actuales["total"],

                )

                for item in datos_actuales["articulos"]:

                    DetallePedido.objects.create(

                        pedido=pedido,

                        producto=(
                            item["articulo"]
                            if item["tipo"] == "producto"
                            else None
                        ),

                        promocion=(
                            item["articulo"]
                            if item["tipo"] == "promocion"
                            else None
                        ),

                        nombre_producto=item["nombre"],

                        cantidad=item["cantidad"],

                        precio_unitario=item["precio"],

                    )

            guardar_carrito(request, {})

            messages.success(
                request,
                f"Tu pedido #{pedido.id} se registró correctamente."
            )

            return redirect("mis_pedidos")

    datos["form"] = form

    return render(
        request,
        "restaurante/checkout.html",
        datos
    )


# ==========================================
# HISTORIAL DE PEDIDOS DEL CLIENTE
# ==========================================

@login_required(login_url="login")
def mis_pedidos(request):

    comprobar_cliente(request)

    pedidos = Pedido.objects.filter(

        cliente=request.user

    ).prefetch_related("detalles").order_by("-fecha")

    return render(

        request,

        "restaurante/mis_pedidos.html",

        {
            "pedidos": pedidos
        }

    )