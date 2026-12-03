from django import forms
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.core.files.uploadedfile import UploadedFile

from .models import Promocion, Producto
from .views import administrador_required


# ==========================================
# FORMULARIO DE PROMOCIONES
# ==========================================

class PromocionForm(forms.ModelForm):

    class Meta:

        model = Promocion

        fields = [
            "nombre",
            "descripcion",
            "precio",
            "imagen",
            "productos",
            "fecha_inicio",
            "fecha_fin",
            "activa",
        ]

        widgets = {

            "nombre": forms.TextInput(attrs={
                "placeholder": "Ej. Combo de antojitos"
            }),

            "descripcion": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Describe la promoción"
            }),

            "precio": forms.NumberInput(attrs={
                "min": "0",
                "step": "0.01"
            }),

            "fecha_inicio": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),

            "fecha_fin": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),

            "productos": forms.CheckboxSelectMultiple(),

            "imagen": forms.ClearableFileInput(attrs={
                "accept": "image/*"
            }),

        }

    def clean_imagen(self):

        imagen = self.cleaned_data.get("imagen")

        if isinstance(imagen, UploadedFile):

            if imagen.size > 5 * 1024 * 1024:

                raise forms.ValidationError(
                    "La fotografía no debe superar los 5 MB."
                )

        return imagen

    def clean(self):

        datos = super().clean()

        inicio = datos.get("fecha_inicio")
        fin = datos.get("fecha_fin")

        if inicio and fin and fin < inicio:

            self.add_error(
                "fecha_fin",
                "La fecha final no puede ser anterior a la inicial."
            )

        return datos


# ==========================================
# PROMOCIONES PÚBLICAS
# ==========================================

def promociones(request):

    hoy = timezone.localdate()

    promociones_activas = Promocion.objects.filter(

        activa=True,
        fecha_inicio__lte=hoy

    ).filter(

        Q(fecha_fin__isnull=True) |
        Q(fecha_fin__gte=hoy)

    ).prefetch_related("productos").order_by("-id")

    return render(

        request,

        "restaurante/promociones.html",

        {
            "promociones": promociones_activas
        }

    )


# ==========================================
# ADMINISTRAR PROMOCIONES
# ==========================================

@administrador_required
def administrar_promociones(request):

    promociones_registradas = Promocion.objects.all()

    hoy = timezone.localdate()

    vigentes = promociones_registradas.filter(

        activa=True,
        fecha_inicio__lte=hoy

    ).filter(

        Q(fecha_fin__isnull=True) |
        Q(fecha_fin__gte=hoy)

    )

    return render(

        request,

        "restaurante/administrar_promociones.html",

        {
            "promociones": promociones_registradas,
            "total_promociones": promociones_registradas.count(),
            "total_vigentes": vigentes.count()
        }

    )


# ==========================================
# AGREGAR PROMOCIÓN
# ==========================================

@administrador_required
def agregar_promocion(request):

    form = PromocionForm()

    if request.method == "POST":

        form = PromocionForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "La promoción se agregó correctamente."
            )

            return redirect("administrar_promociones")

    return render(

        request,

        "restaurante/promocion_form.html",

        {
            "form": form,
            "editando": False
        }

    )


# ==========================================
# EDITAR PROMOCIÓN
# ==========================================

@administrador_required
def editar_promocion(request, promocion_id):

    promocion = get_object_or_404(
        Promocion,
        pk=promocion_id
    )

    form = PromocionForm(instance=promocion)

    if request.method == "POST":

        form = PromocionForm(

            request.POST,
            request.FILES,
            instance=promocion

        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "La promoción se actualizó correctamente."
            )

            return redirect("administrar_promociones")

    return render(

        request,

        "restaurante/promocion_form.html",

        {
            "form": form,
            "promocion": promocion,
            "editando": True
        }

    )


# ==========================================
# ACTIVAR O DESACTIVAR PROMOCIÓN
# ==========================================

@administrador_required
@require_POST
def cambiar_estado_promocion(request, promocion_id):

    promocion = get_object_or_404(
        Promocion,
        pk=promocion_id
    )

    promocion.activa = not promocion.activa

    promocion.save(update_fields=["activa"])

    messages.success(
        request,
        "El estado de la promoción se actualizó."
    )

    return redirect("administrar_promociones")


# ==========================================
# ELIMINAR PROMOCIÓN
# ==========================================

@administrador_required
@require_POST
def eliminar_promocion(request, promocion_id):

    promocion = get_object_or_404(
        Promocion,
        pk=promocion_id
    )

    promocion.delete()

    messages.success(
        request,
        "La promoción se eliminó correctamente."
    )

    return redirect("administrar_promociones")