from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count
from django.views.decorators.http import require_POST

from .models import Categoria, Producto
from .views import administrador_required


# ==========================================
# FORMULARIO DE CATEGORÍAS
# ==========================================

class CategoriaForm(forms.ModelForm):

    class Meta:

        model = Categoria

        fields = [
            "nombre",
            "descripcion",
            "imagen",
            "activa"
        ]

        widgets = {

            "nombre": forms.TextInput(attrs={
                "placeholder": "Nombre de la categoría"
            }),

            "descripcion": forms.Textarea(attrs={
                "placeholder": "Descripción de la categoría",
                "rows": 3
            }),

            "imagen": forms.ClearableFileInput(attrs={
                "accept": "image/*"
            }),

        }

    def clean_nombre(self):

        nombre = self.cleaned_data["nombre"].strip()

        categorias = Categoria.objects.filter(
            nombre__iexact=nombre
        )

        if self.instance.pk:

            categorias = categorias.exclude(
                pk=self.instance.pk
            )

        if categorias.exists():

            raise forms.ValidationError(
                "Ya existe una categoría con ese nombre."
            )

        return nombre

    def clean_imagen(self):

        imagen = self.cleaned_data.get("imagen")

        if imagen and getattr(imagen, "size", 0) > 5 * 1024 * 1024:

            raise forms.ValidationError(
                "La imagen no puede superar los 5 MB."
            )

        return imagen


# ==========================================
# LISTAR Y AGREGAR CATEGORÍAS
# ==========================================

@administrador_required
def administrar_categorias(request):

    form = CategoriaForm()

    if request.method == "POST":

        form = CategoriaForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "La categoría se agregó correctamente."
            )

            return redirect("administrar_categorias")

    categorias = Categoria.objects.annotate(
        total_productos=Count("productos")
    ).order_by("nombre")

    return render(

        request,

        "restaurante/administrar_categorias.html",

        {
            "form": form,
            "categorias": categorias,
            "editando": False,
            "total_categorias": categorias.count(),
            "total_activas": categorias.filter(
                activa=True
            ).count()
        }

    )


# ==========================================
# EDITAR CATEGORÍA
# ==========================================

@administrador_required
def editar_categoria(request, categoria_id):

    categoria = get_object_or_404(
        Categoria,
        pk=categoria_id
    )

    form = CategoriaForm(instance=categoria)

    if request.method == "POST":

        form = CategoriaForm(

            request.POST,
            request.FILES,
            instance=categoria

        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "La categoría se actualizó correctamente."
            )

            return redirect("administrar_categorias")

    categorias = Categoria.objects.annotate(
        total_productos=Count("productos")
    ).order_by("nombre")

    return render(

        request,

        "restaurante/administrar_categorias.html",

        {
            "form": form,
            "categorias": categorias,
            "categoria": categoria,
            "editando": True,
            "total_categorias": categorias.count(),
            "total_activas": categorias.filter(
                activa=True
            ).count()
        }

    )


# ==========================================
# ACTIVAR O DESACTIVAR CATEGORÍA
# ==========================================

@administrador_required
@require_POST
def cambiar_estado_categoria(request, categoria_id):

    categoria = get_object_or_404(
        Categoria,
        pk=categoria_id
    )

    categoria.activa = not categoria.activa

    categoria.save(update_fields=["activa"])

    estado = "activada" if categoria.activa else "desactivada"

    messages.success(
        request,
        f"La categoría fue {estado} correctamente."
    )

    return redirect("administrar_categorias")


# ==========================================
# ELIMINAR CATEGORÍA
# ==========================================

@administrador_required
@require_POST
def eliminar_categoria(request, categoria_id):

    categoria = get_object_or_404(
        Categoria,
        pk=categoria_id
    )

    if Producto.objects.filter(categoria=categoria).exists():

        messages.error(
            request,
            "No puedes eliminar una categoría que tiene "
            "platillos asociados. Primero reasigna los platillos."
        )

        return redirect("administrar_categorias")

    categoria.delete()

    messages.success(
        request,
        "La categoría se eliminó correctamente."
    )

    return redirect("administrar_categorias")