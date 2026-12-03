
from django.contrib import admin
from .models import Producto, ConfiguracionRestaurante


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "precio", "disponible")
    search_fields = ("nombre",)
    list_filter = ("disponible",)


@admin.register(ConfiguracionRestaurante)
class ConfiguracionRestauranteAdmin(admin.ModelAdmin):
    list_display = ("__str__", "telefono_ordenes", "telefono_repartidor")
