from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Count, Q
from django.db import transaction
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.cache import never_cache

from .models import Conversacion, Mensaje
from .views import administrador_required


# ==========================================
# PERMISOS Y UTILIDADES
# ==========================================

def usuario_autorizado(request):

    return (
        request.user.is_authenticated
        and request.user.is_active
    )


def serializar_mensaje(mensaje, usuario):

    return {
        "id": mensaje.id,
        "contenido": mensaje.contenido,
        "propio": mensaje.remitente_id == usuario.id,
        "remitente": (
            "Cenaduría Amalia"
            if mensaje.remitente.is_staff
            else mensaje.remitente.username
        ),
        "fecha": timezone.localtime(
            mensaje.fecha
        ).strftime("%d/%m/%Y %H:%M"),
        "leido": mensaje.leido,
    }


# ==========================================
# OBTENER MENSAJES DEL CLIENTE
# ==========================================

@never_cache
@require_GET
def chat_cliente_mensajes(request):

    if not usuario_autorizado(request):

        return JsonResponse(
            {"error": "Debes iniciar sesión."},
            status=401
        )

    if request.user.is_staff:

        return JsonResponse(
            {"error": "Acceso no permitido."},
            status=403
        )

    conversacion = Conversacion.objects.filter(
        cliente=request.user
    ).first()

    if conversacion is None:

        return JsonResponse({
            "mensajes": [],
            "activa": True
        })

    mensajes = list(
        conversacion.mensajes.select_related(
            "remitente"
        ).order_by("-id")[:200]
    )

    mensajes.reverse()

    return JsonResponse({

        "mensajes": [

            serializar_mensaje(
                mensaje,
                request.user
            )

            for mensaje in mensajes

        ],

        "activa": conversacion.activa

    })


# ==========================================
# ENVIAR MENSAJE DEL CLIENTE
# ==========================================

@require_POST
def chat_cliente_enviar(request):

    if not usuario_autorizado(request):

        return JsonResponse(
            {"error": "Debes iniciar sesión."},
            status=401
        )

    if request.user.is_staff:

        return JsonResponse(
            {"error": "Acceso no permitido."},
            status=403
        )

    contenido = request.POST.get(
        "contenido", ""
    ).strip()

    if not contenido or len(contenido) > 2000:

        return JsonResponse(
            {"error": "Escribe entre 1 y 2000 caracteres."},
            status=400
        )

    with transaction.atomic():

        conversacion, creada = (
            Conversacion.objects.get_or_create(
                cliente=request.user
            )
        )

        conversacion = (
            Conversacion.objects.select_for_update()
            .get(pk=conversacion.pk)
        )

        if not conversacion.activa:

            return JsonResponse(
                {"error": "Esta conversación está cerrada."},
                status=403
            )

        mensaje = Mensaje.objects.create(

            conversacion=conversacion,
            remitente=request.user,
            contenido=contenido,
            leido=False

        )

        conversacion.save(
            update_fields=["actualizada"]
        )

    return JsonResponse({

        "ok": True,

        "mensaje": serializar_mensaje(
            mensaje,
            request.user
        )

    })


# ==========================================
# NOTIFICACIONES DEL CLIENTE
# ==========================================

@never_cache
@require_GET
def chat_cliente_no_leidos(request):

    if not usuario_autorizado(request):

        return JsonResponse(
            {"error": "Debes iniciar sesión."},
            status=401
        )

    if request.user.is_staff:

        return JsonResponse(
            {"error": "Acceso no permitido."},
            status=403
        )

    cantidad = Mensaje.objects.filter(

        conversacion__cliente=request.user,
        leido=False

    ).exclude(

        remitente=request.user

    ).count()

    return JsonResponse({
        "cantidad": cantidad
    })


# ==========================================
# MARCAR MENSAJES COMO LEÍDOS
# ==========================================

@require_POST
def chat_cliente_leer(request):

    if not usuario_autorizado(request):

        return JsonResponse(
            {"error": "Debes iniciar sesión."},
            status=401
        )

    if request.user.is_staff:

        return JsonResponse(
            {"error": "Acceso no permitido."},
            status=403
        )

    try:

        ultimo_id = int(
            request.POST.get("ultimo_id", "0")
        )

    except ValueError:

        return JsonResponse(
            {"error": "Mensaje inválido."},
            status=400
        )

    Mensaje.objects.filter(

        conversacion__cliente=request.user,
        leido=False,
        id__lte=ultimo_id

    ).exclude(

        remitente=request.user

    ).update(leido=True)

    return JsonResponse({"ok": True})


# ==========================================
# PANEL DE CONVERSACIONES
# ==========================================

@administrador_required
def administrar_mensajes(request):

    conversaciones = Conversacion.objects.select_related(

        "cliente"

    ).annotate(

        pendientes=Count(

            "mensajes",

            filter=Q(
                mensajes__leido=False,
                mensajes__remitente_id=models_cliente()
            )

        )

    ).order_by("-actualizada")

    return render(

        request,

        "restaurante/administrar_mensajes.html",

        {
            "conversaciones": conversaciones
        }

    )


def models_cliente():

    from django.db.models import F

    return F("cliente_id")


# ==========================================
# MENSAJES DE UNA CONVERSACIÓN
# ==========================================

@administrador_required
@never_cache
@require_GET
def chat_admin_mensajes(request, conversacion_id):

    conversacion = get_object_or_404(
        Conversacion,
        pk=conversacion_id
    )

    mensajes = list(

        conversacion.mensajes.select_related(
            "remitente"
        ).order_by("-id")[:200]

    )

    mensajes.reverse()

    return JsonResponse({

        "mensajes": [

            serializar_mensaje(
                mensaje,
                request.user
            )

            for mensaje in mensajes

        ],

        "cliente": conversacion.cliente.username,

        "activa": conversacion.activa

    })


# ==========================================
# RESPONDER AL CLIENTE
# ==========================================

@administrador_required
@require_POST
def chat_admin_enviar(request, conversacion_id):

    contenido = request.POST.get(
        "contenido", ""
    ).strip()

    if not contenido or len(contenido) > 2000:

        return JsonResponse(
            {"error": "Escribe entre 1 y 2000 caracteres."},
            status=400
        )

    with transaction.atomic():

        conversacion = get_object_or_404(

            Conversacion.objects.select_for_update(),

            pk=conversacion_id

        )

        if not conversacion.activa:

            return JsonResponse(
                {"error": "La conversación está cerrada."},
                status=403
            )

        mensaje = Mensaje.objects.create(

            conversacion=conversacion,

            remitente=request.user,

            contenido=contenido,

            leido=False

        )

        conversacion.save(
            update_fields=["actualizada"]
        )

    return JsonResponse({

        "ok": True,

        "mensaje": serializar_mensaje(
            mensaje,
            request.user
        )

    })


# ==========================================
# MARCAR MENSAJES LEÍDOS POR EL ADMIN
# ==========================================

@administrador_required
@require_POST
def chat_admin_leer(request, conversacion_id):

    conversacion = get_object_or_404(
        Conversacion,
        pk=conversacion_id
    )

    try:

        ultimo_id = int(
            request.POST.get("ultimo_id", "0")
        )

    except ValueError:

        return JsonResponse(
            {"error": "Mensaje inválido."},
            status=400
        )

    conversacion.mensajes.filter(

        remitente_id=conversacion.cliente_id,

        leido=False,

        id__lte=ultimo_id

    ).update(leido=True)

    return JsonResponse({"ok": True})


# ==========================================
# NOTIFICACIONES DEL ADMINISTRADOR
# ==========================================

@administrador_required
@never_cache
@require_GET
def chat_admin_notificaciones(request):

    from django.db.models import F

    cantidad = Mensaje.objects.filter(

        leido=False,

        remitente_id=F("conversacion__cliente_id")

    ).count()

    conversaciones = Conversacion.objects.select_related(

        "cliente"

    ).annotate(

        pendientes=Count(

            "mensajes",

            filter=Q(
                mensajes__leido=False,
                mensajes__remitente_id=F("cliente_id")
            )

        )

    ).order_by("-actualizada")

    return JsonResponse({

        "cantidad": cantidad,

        "conversaciones": [

            {
                "id": conversacion.id,
                "cliente": conversacion.cliente.username,
                "pendientes": conversacion.pendientes,
                "activa": conversacion.activa,
            }

            for conversacion in conversaciones

        ]

    })