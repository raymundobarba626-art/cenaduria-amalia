from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Q

from .models import Opinion
from .views import administrador_required


# ==========================================
# FORMULARIO DE OPINIONES
# ==========================================

class OpinionForm(forms.ModelForm):

    calificacion = forms.TypedChoiceField(
        choices=[
            (5, "5 estrellas"),
            (4, "4 estrellas"),
            (3, "3 estrellas"),
            (2, "2 estrellas"),
            (1, "1 estrella"),
        ],
        coerce=int,
        widget=forms.RadioSelect,
        required=True
    )

    comentario = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={
            "rows": 4,
            "placeholder": "Cuéntanos cómo fue tu experiencia..."
        })
    )

    class Meta:

        model = Opinion

        fields = [
            "calificacion",
            "comentario"
        ]


# ==========================================
# PERMISOS DE CLIENTES
# ==========================================

def comprobar_cliente(request):

    if request.user.is_staff:

        raise PermissionDenied


# ==========================================
# OPINIONES PÚBLICAS
# ==========================================

def opiniones(request):

    form = OpinionForm()

    if request.method == "POST":

        if not request.user.is_authenticated:

            return redirect("login")

        comprobar_cliente(request)

        form = OpinionForm(request.POST)

        if form.is_valid():

            opinion = form.save(commit=False)

            opinion.cliente = request.user

            opinion.visible = True

            opinion.save()

            messages.success(
                request,
                "¡Gracias por compartir tu experiencia!"
            )

            return redirect("opiniones")

    opiniones_publicas = Opinion.objects.filter(
        visible=True
    ).select_related("cliente").order_by("-fecha")

    promedio = opiniones_publicas.aggregate(
        promedio=Avg("calificacion")
    )["promedio"]

    distribucion = []

    total_calificadas = opiniones_publicas.filter(
        calificacion__isnull=False
    ).count()

    for estrella in range(5, 0, -1):

        cantidad = opiniones_publicas.filter(
            calificacion=estrella
        ).count()

        porcentaje = (
            cantidad * 100 // total_calificadas
            if total_calificadas else 0
        )

        distribucion.append({

            "estrella": estrella,
            "cantidad": cantidad,
            "porcentaje": porcentaje

        })

    return render(

        request,

        "restaurante/opiniones.html",

        {

            "opiniones": opiniones_publicas,

            "form": form,

            "promedio": promedio,

            "total_opiniones": opiniones_publicas.count(),

            "total_calificadas": total_calificadas,

            "distribucion": distribucion,

        }

    )


# ==========================================
# EDITAR OPINIÓN PROPIA
# ==========================================

@login_required(login_url="login")
def editar_opinion(request, opinion_id):

    comprobar_cliente(request)

    opinion = get_object_or_404(

        Opinion,

        pk=opinion_id,

        cliente=request.user

    )

    form = OpinionForm(instance=opinion)

    if request.method == "POST":

        form = OpinionForm(

            request.POST,

            instance=opinion

        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Tu opinión se actualizó correctamente."
            )

            return redirect("opiniones")

    return render(

        request,

        "restaurante/editar_opinion.html",

        {

            "form": form,

            "opinion": opinion

        }

    )


# ==========================================
# ELIMINAR OPINIÓN PROPIA
# ==========================================

@login_required(login_url="login")
@require_POST
def eliminar_opinion(request, opinion_id):

    comprobar_cliente(request)

    opinion = get_object_or_404(

        Opinion,

        pk=opinion_id,

        cliente=request.user

    )

    opinion.delete()

    messages.success(
        request,
        "Tu opinión se eliminó correctamente."
    )

    return redirect("opiniones")


# ==========================================
# ADMINISTRAR OPINIONES
# ==========================================

@administrador_required
def administrar_opiniones(request):

    opiniones_registradas = Opinion.objects.select_related(
        "cliente"
    ).order_by("-fecha")

    busqueda = request.GET.get(
        "q", ""
    ).strip()[:100]

    estado = request.GET.get(
        "estado", ""
    )

    calificacion = request.GET.get(
        "calificacion", ""
    )

    if busqueda:

        opiniones_registradas = opiniones_registradas.filter(

            Q(cliente__username__icontains=busqueda) |

            Q(comentario__icontains=busqueda)

        )

    if estado == "visible":

        opiniones_registradas = opiniones_registradas.filter(
            visible=True
        )

    elif estado == "oculta":

        opiniones_registradas = opiniones_registradas.filter(
            visible=False
        )

    if calificacion in ["1", "2", "3", "4", "5"]:

        opiniones_registradas = opiniones_registradas.filter(
            calificacion=int(calificacion)
        )

    promedio = Opinion.objects.filter(
        visible=True
    ).aggregate(

        promedio=Avg("calificacion")

    )["promedio"]

    return render(

        request,

        "restaurante/administrar_opiniones.html",

        {

            "opiniones": opiniones_registradas,

            "total_opiniones": Opinion.objects.count(),

            "total_visibles": Opinion.objects.filter(
                visible=True
            ).count(),

            "total_ocultas": Opinion.objects.filter(
                visible=False
            ).count(),

            "promedio": promedio,

            "busqueda": busqueda,

            "estado_actual": estado,

            "calificacion_actual": calificacion,

        }

    )


# ==========================================
# OCULTAR O MOSTRAR OPINIÓN
# ==========================================

@administrador_required
@require_POST
def cambiar_estado_opinion(request, opinion_id):

    opinion = get_object_or_404(

        Opinion,

        pk=opinion_id

    )

    opinion.visible = not opinion.visible

    opinion.save(update_fields=["visible"])

    estado = "visible" if opinion.visible else "oculta"

    messages.success(

        request,

        f"La opinión ahora está {estado}."

    )

    return redirect("administrar_opiniones")


# ==========================================
# ELIMINAR OPINIÓN COMO ADMINISTRADOR
# ==========================================

@administrador_required
@require_POST
def eliminar_opinion_admin(request, opinion_id):

    opinion = get_object_or_404(

        Opinion,

        pk=opinion_id

    )

    opinion.delete()

    messages.success(

        request,

        "La opinión se eliminó correctamente."

    )

    return redirect("administrar_opiniones") 