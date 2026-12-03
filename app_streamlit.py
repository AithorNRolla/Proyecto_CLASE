import copy
import random
import streamlit as st

from db_mysql import cargar_impresoras_mysql, cargar_productos_mysql
from prueba_produccion import (
    agregar_al_carro,
    calcular_total_carro,
    vaciar_carro,
    confirmar_pedido,
)

# --- CONFIGURACIÓN DE IMÁGENES ---
# Pon aquí rutas locales (ej. "imagenes/marca_personal.webp") o URLs directas válidas
MARCA_PERSONAL_URL = "imagenes/marca_personal.webp"
FONDO_GENERICO_URL = "https://i.pinimg.com/1200x/7a/8a/6e/7a8a6e0e6c2fa0deb4df9fb342fc4be1.jpg"

CATALOGO_ALTO_PX = 220
DETALLE_ALTO_PX = 350
VISTA_SEC_ALTO_PX = 260
CARRITO_ALTO_PX = 95
DETALLE_IMG_PX = 650

st.set_page_config(page_title="Tienda de Aitor", layout="wide")

impresoras = cargar_impresoras_mysql()
datos = cargar_productos_mysql()

if "carro" not in st.session_state:
    st.session_state.carro = []

if "resultado" not in st.session_state:
    st.session_state.resultado = None

if "vista" not in st.session_state:
    st.session_state.vista = "portada"

if "catalogo_sel" not in st.session_state:
    st.session_state.catalogo_sel = None

if "producto_sel_id" not in st.session_state:
    st.session_state.producto_sel_id = None

if "orden_aleatorio" not in st.session_state or len(st.session_state.orden_aleatorio) != len(datos):
    indices = list(range(len(datos)))
    random.shuffle(indices)
    st.session_state.orden_aleatorio = indices

carro = st.session_state.carro
catalogos = sorted({getattr(p, "catalogo", "General") for p in datos})

usar_fondo_translucido = st.session_state.vista in ("portada", "catalogo")

css_fondo = ""
if usar_fondo_translucido:
    capa_imagen = ""
    if FONDO_GENERICO_URL:
        capa_imagen = (
            ".stApp::before {"
            '  content: "";'
            "  position: fixed;"
            "  inset: 0;"
            f'  background-image: url("{FONDO_GENERICO_URL}");'
            "  background-size: cover;"
            "  background-position: center;"
            "  opacity: 0.13;"
            "  pointer-events: none;"
            "  z-index: 0;"
            "}"
        )
    css_fondo = (
        ".stApp {"
        "  background-color: #ede2d2;"
        "  color: #241b18;"
        "}"
        + capa_imagen
        + ".stApp > header {"
        "  background-color: transparent !important;"
        "}"
        '[data-testid="stAppViewContainer"] > .main {'
        "  position: relative;"
        "  z-index: 1;"
        "}"
    )

css_base = """
<style>
__CSS_FONDO__
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}
/* Sidebar cálido-gótico suave */
[data-testid="stSidebar"] {
    background-color: #e3d5c1;
    border-right: 1px solid #cbbba4;
}
[data-testid="stSidebar"] * {
    color: #241b18;
}
/* Botones en negro con letras blancas */
.stButton > button,
[data-testid="stSidebar"] .stButton > button {
    background-color: #111111 !important;
    color: #ffffff !important;
    border: 1px solid #111111 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
.stButton > button p,
.stButton > button span,
[data-testid="stSidebar"] .stButton > button p,
[data-testid="stSidebar"] .stButton > button span {
    color: #ffffff !important;
}
.stButton > button:hover,
[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #262626 !important;
    color: #ffffff !important;
    border-color: #262626 !important;
}
/* Botón flotante del carrito arriba a la derecha */
div[data-testid="stVerticalBlock"]:has(> div.floating-cart-anchor) {
    position: fixed;
    top: 3.6rem;
    right: 2.2rem;
    z-index: 9999;
    width: auto;
}
div[data-testid="stVerticalBlock"]:has(> div.floating-cart-anchor) button {
    background-color: #111111 !important;
    color: #ffffff !important;
    border: 1px solid #2b2b2b !important;
    border-radius: 999px !important;
    padding: 0.45rem 1.2rem !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28) !important;
    font-weight: 600 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.floating-cart-anchor) button:hover {
    background-color: #262626 !important;
}
/* Miniaturas sin recortar ni achastar */
.etsy-catalogo-box {
    width: 100%;
    height: __CATALOGO_ALTO_PX__px;
    background-color: rgba(255, 250, 244, 0.55);
    border: 1px solid rgba(59, 35, 34, 0.22);
    border-radius: 10px;
    padding: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}
.etsy-catalogo-box img { 
    max-width: 100%;
    max-height: 100%;
    width: auto;
    height: auto;
    object-fit: contain;
    border-radius: 6px;
}
/* Todas las imágenes en vista de detalle: mismo tamaño y escalan con DETALLE_ALTO_PX */
.etsy-detalle-principal,
.etsy-detalle-sec {
    width: 100%;
    padding: 8px;
    background-color: rgba(255, 250, 244, 0.6);
    border: 1px solid rgba(59, 35, 34, 0.22);
    border-radius: 10px;
    margin-bottom: 12px;
}
.etsy-detalle-principal img,
.etsy-detalle-sec img {
    display: block;
    width: 100%;
    height: __DETALLE_IMG_PX__px;
    object-fit: contain;
    border-radius: 6px;
}
/* Vistas secundarias grandes en detalle */
.etsy-detalle-sec {
    width: 100%;
    min-height: __VISTA_SEC_ALTO_PX__px;
    background-color: rgba(255, 250, 244, 0.55);
    border: 1px solid rgba(59, 35, 34, 0.22);
    border-radius: 10px;
    padding: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.etsy-detalle-sec img {
    width: 100%;
    max-height: __VISTA_SEC_ALTO_PX__px;
    object-fit: contain;
    border-radius: 6px;
}
/* Miniatura en carrito */
.etsy-carrito-box {
    width: 100%;
    height: __CARRITO_ALTO_PX__px;
    background-color: rgba(255, 250, 244, 0.55);
    border: 1px solid rgba(59, 35, 34, 0.2);
    border-radius: 8px;
    padding: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}
.etsy-carrito-box img {
    max-width: 100%;
    max-height: 100%;
    width: auto;
    height: auto;
    object-fit: contain;
    border-radius: 4px;
}
.etsy-banner {
    background-color: rgba(255, 250, 244, 0.65);
    border: 1px solid rgba(59, 35, 34, 0.28);
    border-radius: 10px;
    padding: 14px 20px;
    margin-bottom: 22px;
    text-align: center;
    font-size: 0.98rem;
}
.etsy-titulo-item {
    margin-top: 8px;
    margin-bottom: 2px;
    font-weight: 600;
}
.etsy-precio-item {
    margin-bottom: 10px;
    font-weight: 700;
    color: #4a2524;
}
</style>
"""

css_final = (
    css_base.replace("__CSS_FONDO__", css_fondo)
    .replace("__CATALOGO_ALTO_PX__", str(CATALOGO_ALTO_PX))
    .replace("__DETALLE_IMG_PX__", str(DETALLE_IMG_PX))
    .replace("__CARRITO_ALTO_PX__", str(CARRITO_ALTO_PX))
)
st.markdown(css_final, unsafe_allow_html=True)


def ir_a_portada():
    st.session_state.vista = "portada"
    st.session_state.catalogo_sel = None
    st.session_state.producto_sel_id = None


def ir_a_catalogo(cat):
    st.session_state.vista = "catalogo"
    st.session_state.catalogo_sel = cat
    st.session_state.producto_sel_id = None


def ir_a_detalle(id_prod):
    st.session_state.vista = "detalle"
    st.session_state.producto_sel_id = id_prod


def ir_a_carrito():
    st.session_state.vista = "carrito"


def render_img_clase(url, clase_caja, alt_texto):
    if url:
        st.markdown(
            f'<div class="{clase_caja}"><img src="{url}" alt="{alt_texto}"></div>',
            unsafe_allow_html=True,
        )


def render_grid_productos(lista_productos, prefijo_key):
    n_cols = 3
    for inicio in range(0, len(lista_productos), n_cols):
        fila_items = lista_productos[inicio : inicio + n_cols]
        cols = st.columns(n_cols)
        for idx, prod in enumerate(fila_items):
            with cols[idx]:
                render_img_clase(
                    getattr(prod, "imagen_principal", ""),
                    "etsy-catalogo-box",
                    prod.nombre,
                )
                st.markdown(
                    f'<div class="etsy-titulo-item">{prod.nombre}</div>'
                    f'<div class="etsy-precio-item">{prod.precio:.2f} €</div>',
                    unsafe_allow_html=True,
                )

                c_det, c_add = st.columns(2)
                with c_det:
                    if st.button(
                        "Ver detalle",
                        use_container_width=True,
                        key=f"{prefijo_key}_det_{prod.id_producto}",
                    ):
                        ir_a_detalle(prod.id_producto)
                        st.rerun()
                with c_add:
                    if st.button(
                        "Añadir al carrito",
                        use_container_width=True,
                        key=f"{prefijo_key}_add_{prod.id_producto}",
                    ):
                        agregar_al_carro(carro, copy.deepcopy(prod))
                        st.rerun()


# --- BOTÓN FLOTANTE DE CARRITO (ARRIBA A LA DERECHA) ---
with st.container():
    st.markdown('<div class="floating-cart-anchor"></div>', unsafe_allow_html=True)
    if st.button(f"Carrito ({len(carro)})", key="floating_carrito"):
        ir_a_carrito()
        st.rerun()


# --- SIDEBAR IZQUIERDA (MARCA PERSONAL + CATÁLOGOS) ---
with st.sidebar:
    if MARCA_PERSONAL_URL:
        st.image(MARCA_PERSONAL_URL, use_container_width=True)
    st.markdown("<h3 style='text-align:center;'>Tienda de Aitor</h3>", unsafe_allow_html=True)
    st.divider()

    st.subheader("Catálogos")
    for cat in catalogos:
        if st.button(cat, use_container_width=True, key=f"sb_cat_{cat}"):
            ir_a_catalogo(cat)
            st.rerun()


# --- CABECERA SUPERIOR (PULSAR EL TÍTULO VUELVE A PORTADA) ---
if st.button("TIENDA DE AITOR · 3D RESIN ART", key="btn_home_title"):
    ir_a_portada()
    st.rerun()


# ==============================================================================
# 1. PORTADA (PRODUCTOS ALEATORIOS + MÁS PRODUCTOS AL HACER SCROLL)
# ==============================================================================
if st.session_state.vista == "portada":
    st.markdown(
        """
        <div class="etsy-banner">
            Piezas artesanales impresas en resina y diseños personalizados · Explora nuestras creaciones o filtra por catálogo.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not datos:
        st.info("No hay artículos disponibles todavía.")
    else:
        productos_mezclados = [datos[i] for i in st.session_state.orden_aleatorio]

        st.subheader("Creaciones destacadas")
        destacados = productos_mezclados[:3]
        render_grid_productos(destacados, "portada_top")

        resto_productos = productos_mezclados[3:]
        if resto_productos:
            st.divider()
            st.subheader("Más creaciones de la tienda")
            render_grid_productos(resto_productos, "portada_scroll")
        else:
            st.divider()
            st.subheader("Explora toda la colección")
            render_grid_productos(productos_mezclados, "portada_all")


# ==============================================================================
# 2. VISTA DE CATÁLOGO SELECCIONADO (MISMO FONDO TRANSLÚCIDO CÁLIDO)
# ==============================================================================
elif st.session_state.vista == "catalogo":
    cat_actual = st.session_state.catalogo_sel
    st.subheader(f"Catálogo · {cat_actual}")

    items = [p for p in datos if getattr(p, "catalogo", "General") == cat_actual]
    if not items:
        st.info("No hay artículos en este catálogo.")
    else:
        render_grid_productos(items, f"cat_{cat_actual}")


# ==============================================================================
# 3. FICHA DE DETALLE DE UNA FIGURA
# ==============================================================================
elif st.session_state.vista == "detalle":
    prod = next((p for p in datos if p.id_producto == st.session_state.producto_sel_id), None)
    if prod is None:
        st.warning("No se encontró el artículo seleccionado.")
        if st.button("Volver a la tienda"):
            ir_a_portada()
            st.rerun()
    else:
        if st.button("← Volver al catálogo"):
            ir_a_catalogo(getattr(prod, "catalogo", catalogos[0] if catalogos else "General"))
            st.rerun()

        imagenes_ficha = [
            img
            for img in [
                getattr(prod, "imagen_principal", ""),
                getattr(prod, "imagen_2", ""),
                getattr(prod, "imagen_3", ""),
            ]
            if img
        ]

        col_foto, col_info = st.columns([1.6, 1])

        with col_foto:
            if imagenes_ficha:
                cols_gal = st.columns(len(imagenes_ficha))
                for idx, url_img in enumerate(imagenes_ficha):
                    with cols_gal[idx]:
                        render_img_clase(
                            url_img,
                            "etsy-detalle-sec",
                            f"{prod.nombre} vista {idx + 1}",
                        )

        with col_info:
            st.subheader(prod.nombre)
            st.markdown(f"### {prod.precio:.2f} €")
            st.write(f"**Material usado:** {getattr(prod, 'material', prod.color_resina)}")
            st.write(f"**Descripción:** {getattr(prod, 'descripcion', '') or 'Sin descripción.'}")
            st.write("")
            if st.button("Añadir al carrito", key=f"add_det_{prod.id_producto}"):
                agregar_al_carro(carro, copy.deepcopy(prod))
                st.rerun()


# ==============================================================================
# 4. CESTA / CARRITO DE LA COMPRA
# ==============================================================================
elif st.session_state.vista == "carrito":
    st.subheader("Carrito de la compra")

    if not carro:
        st.info("Tu carrito está vacío. Selecciona un catálogo a la izquierda para añadir artículos.")
    else:
        total_euros, _ = calcular_total_carro(carro)
        st.markdown(f"### Total del carrito: {total_euros:.2f} €")
        st.divider()

        for i, prod in enumerate(carro):
            c_img, c_info, c_del = st.columns([1.2, 4.3, 1.5])
            with c_img:
                render_img_clase(getattr(prod, "imagen_principal", ""), "etsy-carrito-box", prod.nombre)
            with c_info:
                st.markdown(f"**{prod.nombre}**")
                st.write(f"**{prod.precio:.2f} €**")
            with c_del:
                if st.button("Eliminar", use_container_width=True, key=f"del_prod_{i}_{prod.id_producto}"):
                    carro.pop(i)
                    st.rerun()
            st.divider()

        col_vaciar, col_confirmar = st.columns(2)
        with col_vaciar:
            if st.button("Vaciar carrito", use_container_width=True):
                vaciar_carro(carro)
                st.rerun()

        with col_confirmar:
            if st.button("Confirmar pedido e imprimir", use_container_width=True):
                st.session_state.resultado = confirmar_pedido(carro, impresoras)
                st.rerun()

    resultado = st.session_state.resultado
    if resultado and resultado["estado"] == "confirmado":
        st.divider()
        st.subheader("Plan de producción y resina")
        st.write(
            f"**Importe total:** {resultado['total_precio']:.2f} € | "
            f"**Resina total:** {resultado['resina_total_pedido_ml']} ml"
        )

        for plan in resultado["planes_productos"]:
            st.markdown(f"#### {plan['producto']}")
            for asig in plan["asignaciones"]:
                st.write(
                    f"- **{asig['parte']}** → {asig['impresora']} ({asig['modelo']}) | "
                    f"{asig['resina_ml']} ml"
                )

        st.markdown("#### Resina acumulada por impresora")
        for imp_nombre, ml in resultado["resina_por_impresora"].items():
            if ml > 0:
                st.write(f"- **{imp_nombre}:** {ml} ml")