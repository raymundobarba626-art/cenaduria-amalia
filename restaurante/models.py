
from decimal import Decimal

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator
)
from django.db.models import Q
from django.utils import timezone


# ==========================================
# CATEGORÍAS
# ==========================================

class Categoria(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    descripcion = models.TextField(blank=True)

    imagen = models.ImageField(
        upload_to="categorias/",
        blank=True,
        null=True
    )

    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.nombre


# ==========================================
# PRODUCTOS Y PLATILLOS
# ==========================================

class Producto(models.Model):

    nombre = models.CharField(max_length=100)

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="productos"
    )

    descripcion = models.TextField(blank=True)

    precio = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ]
    )

    imagen = models.ImageField(
        upload_to="productos/",
        blank=True,
        null=True
    )

    disponible = models.BooleanField(default=True)

    destacado = models.BooleanField(default=False)

    class Meta:
        ordering = ["nombre"]

        constraints = [
            models.CheckConstraint(
                condition=Q(precio__gte=0),
                name="producto_precio_valido"
            )
        ]

    def __str__(self):
        return self.nombre


# ==========================================
# CONFIGURACIÓN DEL RESTAURANTE
# ==========================================

class ConfiguracionRestaurante(models.Model):

    horario = models.TextField(
        default="Jueves a lunes, de 7:30 p. m. a 11:00 p. m. "
                "para cenar y pedir para llevar. De 11:00 p. m. "
                "a 12:00 a. m., solo para llevar."
    )

    telefono_ordenes = models.CharField(
        max_length=20,
        blank=True,
        default=""
    )

    telefono_repartidor = models.CharField(
        max_length=20,
        blank=True,
        default=""
    )

    direccion = models.TextField(blank=True)

    def __str__(self):
        return "Configuración de Cenaduría Amalia"


# ==========================================
# PERFIL DEL CLIENTE
# ==========================================

class PerfilCliente(models.Model):

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="perfil"
    )

    edad = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    telefono = models.CharField(
        max_length=20,
        blank=True
    )

    direccion = models.TextField(blank=True)

    def __str__(self):
        return f"Perfil de {self.usuario.username}"


# ==========================================
# OPINIONES Y CALIFICACIONES
# ==========================================

class Opinion(models.Model):

    cliente = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="opiniones"
    )

    comentario = models.TextField()

    calificacion = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    fecha = models.DateTimeField(auto_now_add=True)

    visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["-fecha"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(calificacion__isnull=True) |
                    Q(calificacion__gte=1, calificacion__lte=5)
                ),
                name="opinion_calificacion_valida"
            )
        ]

    def __str__(self):
        return f"Opinión de {self.cliente.username}"


# ==========================================
# PROMOCIONES
# ==========================================

class Promocion(models.Model):

    nombre = models.CharField(max_length=150)

    descripcion = models.TextField()

    precio = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ]
    )

    imagen = models.ImageField(
        upload_to="promociones/",
        blank=True,
        null=True
    )

    productos = models.ManyToManyField(
        Producto,
        blank=True,
        related_name="promociones"
    )

    fecha_inicio = models.DateField(
        default=timezone.localdate
    )

    fecha_fin = models.DateField(
        null=True,
        blank=True
    )

    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["-id"]

        constraints = [
            models.CheckConstraint(
                condition=Q(precio__gte=0),
                name="promocion_precio_valido"
            ),
            models.CheckConstraint(
                condition=(
                    Q(fecha_fin__isnull=True) |
                    Q(fecha_fin__gte=models.F("fecha_inicio"))
                ),
                name="promocion_fechas_validas"
            )
        ]

    @property
    def vigente(self):

        hoy = timezone.localdate()

        return (
            self.activa
            and self.fecha_inicio <= hoy
            and (
                self.fecha_fin is None
                or self.fecha_fin >= hoy
            )
        )

    def __str__(self):
        return self.nombre


# ==========================================
# PEDIDOS
# ==========================================

class Pedido(models.Model):

    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("confirmado", "Confirmado"),
        ("preparando", "En preparación"),
        ("listo", "Listo"),
        ("entregado", "Entregado"),
        ("cancelado", "Cancelado"),
    ]

    TIPOS_PEDIDO = [
        ("local", "Comer en el establecimiento"),
        ("recoger", "Recoger en el establecimiento"),
        ("domicilio", "Entrega a domicilio"),
    ]

    cliente = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="pedidos"
    )

    nombre_cliente = models.CharField(max_length=150)

    telefono = models.CharField(max_length=20)

    tipo_pedido = models.CharField(
        max_length=20,
        choices=TIPOS_PEDIDO,
        default="recoger"
    )

    direccion = models.TextField(blank=True)

    notas = models.TextField(blank=True)

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default="pendiente"
    )

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    fecha = models.DateTimeField(auto_now_add=True)

    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"Pedido #{self.pk}"


# ==========================================
# DETALLES DE LOS PEDIDOS
# ==========================================

class DetallePedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="detalles"
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    promocion = models.ForeignKey(
        Promocion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    nombre_producto = models.CharField(max_length=150)

    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    precio_unitario = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ]
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gte=1),
                name="detalle_cantidad_valida"
            ),
            models.CheckConstraint(
                condition=Q(precio_unitario__gte=0),
                name="detalle_precio_valido"
            )
        ]

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f"{self.cantidad} x {self.nombre_producto}"


# ==========================================
# CONVERSACIONES DEL CHAT
# ==========================================

class Conversacion(models.Model):

    cliente = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="conversacion"
    )

    creada = models.DateTimeField(auto_now_add=True)

    actualizada = models.DateTimeField(auto_now=True)

    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["-actualizada"]

    def __str__(self):
        return f"Chat con {self.cliente.username}"


# ==========================================
# MENSAJES Y NOTIFICACIONES
# ==========================================

class Mensaje(models.Model):

    conversacion = models.ForeignKey(
        Conversacion,
        on_delete=models.CASCADE,
        related_name="mensajes"
    )

    remitente = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="mensajes_enviados"
    )

    contenido = models.TextField(
        max_length=2000
    )

    leido = models.BooleanField(default=False)

    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["fecha"]

        indexes = [
            models.Index(
                fields=["conversacion", "leido"]
            )
        ]

    def __str__(self):
        return f"Mensaje de {self.remitente.username}"
