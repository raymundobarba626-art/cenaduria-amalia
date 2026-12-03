from django import forms
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.core.files.uploadedfile import UploadedFile

from .models import Producto, Categoria
from .views import administrador_required, obtener_configuracion


# ==========================================
# FORMULARIO DE PLATILLOS
# ==========================================

class ProductoForm(forms.ModelForm):

    class Meta:

        model = Producto

        fields = [
            "nombre",
            "categoria",
            "descripcion",
            "precio",
            "imagen",
            "disponible",
            "destacado",
        ]

        widgets = {

            "nombre": forms.TextInput(attrs={
                "placeholder": "Ej. Pozole rojo"
            }),

            "descripcion": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Describe el platillo"
            }),

            "precio": forms.NumberInput(attrs={
                "min": "0",
                "step": "0.01",
                "placeholder": "0.00"
            }),

            "imagen": forms.ClearableFileInput(attrs={
                "accept": "image/*"
            }),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["categoria"].required = True

        self.fields["categoria"].empty_label = (
            "Selecciona una categoría"
        )

        self.fields["categoria"].queryset = (
            Categoria.objects.all().order_by("nombre")
        )

    def clean_nombre(self):

        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:

            raise forms.ValidationError(
                "Escribe el nombre del platillo."
            )

        return nombre

    def clean_imagen(self):

        imagen = self.cleaned_data.get("imagen")

        if isinstance(imagen, UploadedFile):

            if imagen.size > 5 * 1024 * 1024:

                raise forms.ValidationError(
                    "La fotografía no debe superar los 5 MB."
                )

        return imagen


# ==========================================
# LISTAR Y BUSCAR PLATILLOS
# ==========================================

@administrador_required
def administrar_platillos(request):

    productos = Producto.objects.select_related(
        "categoria"
    ).all()

    categorias = Categoria.objects.all()

    busqueda = request.GET.get(
        "q", ""
    ).strip()[:100]

    categoria_actual = request.GET.get(
        "categoria", ""
    ).strip()

    estado_actual = request.GET.get(
        "estado", ""
    )

    if busqueda:

        productos = productos.filter(

            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)

        )

    if categoria_actual.isdecimal() and len(categoria_actual) <= 9:

        productos = productos.filter(
            categoria_id=int(categoria_actual)
        )

    if estado_actual == "disponible":

        productos = productos.filter(disponible=True)

    elif estado_actual == "agotado":

        productos = productos.filter(disponible=False)

    contexto = {

        "productos": productos.order_by("nombre"),

        "categorias": categorias,

        "busqueda": busqueda,

        "categoria_actual": categoria_actual,

        "estado_actual": estado_actual,

        "total_productos": Producto.objects.count(),

        "total_disponibles": Producto.objects.filter(
            disponible=True
        ).count(),

        "total_agotados": Producto.objects.filter(
            disponible=False
        ).count(),

    }

    return render(
        request,
        "restaurante/administrar_platillos.html",
        contexto
    )


# ==========================================
# AGREGAR PLATILLOS
# ==========================================

@administrador_required
def agregar_producto(request):

    form = ProductoForm()

    if request.method == "POST":

        form = ProductoForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            producto = form.save()

            messages.success(
                request,
                f"El platillo {producto.nombre} se agregó correctamente."
            )

            return redirect("administrar_platillos")

    return render(

        request,

        "restaurante/producto_form.html",

        {
            "form": form,
            "editando": False
        }

    )


# ==========================================
# EDITAR PLATILLOS
# ==========================================

@administrador_required
def editar_producto(request, producto_id):

    producto = get_object_or_404(
        Producto,
        pk=producto_id
    )

    form = ProductoForm(instance=producto)

    if request.method == "POST":

        form = ProductoForm(

            request.POST,
            request.FILES,
            instance=producto

        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "El platillo se actualizó correctamente."
            )

            return redirect("administrar_platillos")

    return render(

        request,

        "restaurante/producto_form.html",

        {
            "form": form,
            "producto": producto,
            "editando": True
        }

    )


# ==========================================
# ELIMINAR PLATILLOS
# ==========================================

@administrador_required
@require_POST
def eliminar_producto(request, producto_id):

    producto = get_object_or_404(
        Producto,
        pk=producto_id
    )

    nombre = producto.nombre

    producto.delete()

    messages.success(
        request,
        f"El platillo {nombre} se eliminó correctamente."
    )

    return redirect("administrar_platillos")


# ==========================================
# CAMBIAR DISPONIBILIDAD
# ==========================================

@administrador_required
@require_POST
def cambiar_estado_producto(request, producto_id):

    producto = get_object_or_404(
        Producto,
        pk=producto_id
    )

    producto.disponible = not producto.disponible

    producto.save(update_fields=["disponible"])

    estado = (
        "disponible"
        if producto.disponible
        else "agotado"
    )

    messages.success(
        request,
        f"{producto.nombre} ahora está marcado como {estado}."
    )

    return redirect("administrar_platillos")


# ==========================================
# PRODUCTOS VISIBLES PARA EL CLIENTE
# ==========================================

def productos_publicos():

    return Producto.objects.filter(

        Q(categoria__isnull=True) |
        Q(categoria__activa=True)

    ).select_related("categoria")


# ==========================================
# INICIO DE LA PÁGINA
# ==========================================

def inicio(request):

    productos = productos_publicos().filter(

        disponible=True

    ).order_by("-destacado", "nombre")

    categorias = Categoria.objects.filter(
        activa=True
    )

    return render(

        request,

        "restaurante/inicio.html",

        {
            "productos": productos,
            "categorias": categorias,
            "configuracion": obtener_configuracion(),
        }

    )


# ==========================================
# MENÚ PÚBLICO
# ==========================================

def menu(request):

    productos = productos_publicos()

    categorias = Categoria.objects.filter(
        activa=True
    )

    busqueda = request.GET.get(
        "q", ""
    ).strip()[:100]

    categoria_actual = request.GET.get(
        "categoria", ""
    ).strip()

    if busqueda:

        productos = productos.filter(

            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)

        )

    if categoria_actual.isdecimal() and len(categoria_actual) <= 9:

        productos = productos.filter(
            categoria_id=int(categoria_actual)
        )

    return render(

        request,

        "restaurante/menu.html",

        {
            "productos": productos.order_by(
                "-disponible",
                "-destacado",
                "nombre"
            ),

            "categorias": categorias,

            "busqueda": busqueda,

            "categoria_actual": categoria_actual,
        }

    )