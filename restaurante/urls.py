from django.urls import path

from . import views
from . import views_admin
from . import views_productos
from . import views_promociones
from . import views_carrito
from . import views_pedidos
from . import views_chat
from . import views_opiniones
from . import views_dashboard


urlpatterns = [

    # INICIO Y AUTENTICACIÓN

    path("", views_productos.inicio),

    path("inicio/", views_productos.inicio, name="inicio"),

    path("login/", views.login_view, name="login"),

    path("login/entrar/", views.login_view, name="login_post"),

    path("registro/", views.registro_view, name="registro"),

    path("cerrar-sesion/", views.cerrar_sesion, name="cerrar_sesion"),


    # PÁGINAS DEL CLIENTE

    path("menu/", views_productos.menu, name="menu"),

    path("mi-perfil/", views.mi_perfil, name="mi_perfil"),

    path("horario/", views.horario, name="horario"),

    path("contacto/", views.contacto, name="contacto"),

    path("promociones/", views_promociones.promociones, name="promociones"),


    # OPINIONES DEL CLIENTE

    path("opiniones/", views_opiniones.opiniones, name="opiniones"),

    path("opiniones/editar/<int:opinion_id>/", views_opiniones.editar_opinion, name="editar_opinion"),

    path("opiniones/eliminar/<int:opinion_id>/", views_opiniones.eliminar_opinion, name="eliminar_opinion"),


    # CARRITO Y PEDIDOS

    path("carrito/", views_carrito.carrito, name="carrito"),

    path("carrito/agregar/<str:tipo>/<int:articulo_id>/", views_carrito.agregar_carrito, name="agregar_carrito"),

    path("carrito/actualizar/<str:tipo>/<int:articulo_id>/", views_carrito.actualizar_carrito, name="actualizar_carrito"),

    path("carrito/eliminar/<str:tipo>/<int:articulo_id>/", views_carrito.eliminar_carrito, name="eliminar_carrito"),

    path("carrito/vaciar/", views_carrito.vaciar_carrito, name="vaciar_carrito"),

    path("checkout/", views_carrito.checkout, name="checkout"),

    path("mis-pedidos/", views_carrito.mis_pedidos, name="mis_pedidos"),


    # CHAT DEL CLIENTE

    path("chat/mensajes/", views_chat.chat_cliente_mensajes, name="chat_cliente_mensajes"),

    path("chat/enviar/", views_chat.chat_cliente_enviar, name="chat_cliente_enviar"),

    path("chat/no-leidos/", views_chat.chat_cliente_no_leidos, name="chat_cliente_no_leidos"),

    path("chat/leer/", views_chat.chat_cliente_leer, name="chat_cliente_leer"),


    # DASHBOARD ADMINISTRATIVO

    path("administracion/", views_dashboard.dashboard, name="panel_administrador"),


    # CRUD DE PLATILLOS

    path("administracion/platillos/", views_productos.administrar_platillos, name="administrar_platillos"),

    path("administracion/agregar-producto/", views_productos.agregar_producto, name="agregar_producto"),

    path("administracion/editar-producto/<int:producto_id>/", views_productos.editar_producto, name="editar_producto"),

    path("administracion/eliminar-producto/<int:producto_id>/", views_productos.eliminar_producto, name="eliminar_producto"),

    path("administracion/estado-producto/<int:producto_id>/", views_productos.cambiar_estado_producto, name="cambiar_estado_producto"),


    # CRUD DE CATEGORÍAS

    path("administracion/categorias/", views_admin.administrar_categorias, name="administrar_categorias"),

    path("administracion/categorias/editar/<int:categoria_id>/", views_admin.editar_categoria, name="editar_categoria"),

    path("administracion/categorias/estado/<int:categoria_id>/", views_admin.cambiar_estado_categoria, name="cambiar_estado_categoria"),

    path("administracion/categorias/eliminar/<int:categoria_id>/", views_admin.eliminar_categoria, name="eliminar_categoria"),


    # CRUD DE PROMOCIONES

    path("administracion/promociones/", views_promociones.administrar_promociones, name="administrar_promociones"),

    path("administracion/promociones/agregar/", views_promociones.agregar_promocion, name="agregar_promocion"),

    path("administracion/promociones/editar/<int:promocion_id>/", views_promociones.editar_promocion, name="editar_promocion"),

    path("administracion/promociones/estado/<int:promocion_id>/", views_promociones.cambiar_estado_promocion, name="cambiar_estado_promocion"),

    path("administracion/promociones/eliminar/<int:promocion_id>/", views_promociones.eliminar_promocion, name="eliminar_promocion"),


    # ADMINISTRACIÓN DE PEDIDOS

    path("administracion/pedidos/", views_pedidos.administrar_pedidos, name="administrar_pedidos"),

    path("administracion/pedidos/<int:pedido_id>/", views_pedidos.detalle_pedido_admin, name="detalle_pedido_admin"),

    path("administracion/pedidos/estado/<int:pedido_id>/", views_pedidos.cambiar_estado_pedido, name="cambiar_estado_pedido"),


    # CHAT DEL ADMINISTRADOR

    path("administracion/mensajes/", views_chat.administrar_mensajes, name="administrar_mensajes"),

    path("administracion/chat/notificaciones/", views_chat.chat_admin_notificaciones, name="chat_admin_notificaciones"),

    path("administracion/chat/<int:conversacion_id>/mensajes/", views_chat.chat_admin_mensajes, name="chat_admin_mensajes"),

    path("administracion/chat/<int:conversacion_id>/enviar/", views_chat.chat_admin_enviar, name="chat_admin_enviar"),

    path("administracion/chat/<int:conversacion_id>/leer/", views_chat.chat_admin_leer, name="chat_admin_leer"),


    # ADMINISTRACIÓN DE OPINIONES

    path("administracion/opiniones/", views_opiniones.administrar_opiniones, name="administrar_opiniones"),

    path("administracion/opiniones/estado/<int:opinion_id>/", views_opiniones.cambiar_estado_opinion, name="cambiar_estado_opinion"),

    path("administracion/opiniones/eliminar/<int:opinion_id>/", views_opiniones.eliminar_opinion_admin, name="eliminar_opinion_admin"),


    # CONFIGURACIÓN

    path("administracion/horario/", views.editar_horario, name="editar_horario"),

    path("administracion/telefonos/", views.editar_telefonos, name="editar_telefonos"),

]