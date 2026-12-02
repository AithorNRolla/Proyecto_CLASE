import copy
import streamlit as st

from db_mysql import cargar_impresoras_mysql, cargar_productos_mysql
from prueba_produccion import (
    agregar_al_carro,
    calcular_total_carro,
    eliminar_parte_producto,
    vaciar_carro,
    confirmar_pedido,
)

impresoras = cargar_impresoras_mysql()
datos = cargar_productos_mysql()

#from prueba_produccion import (
   # impresoras,
   # datos,
    #agregar_al_carro,
    #calcular_total_carro,
    #eliminar_parte_producto,
    #vaciar_carro,
    #confirmar_pedido,
#)

st.set_page_config(page_title="Tienda 3D Elegoo", layout="wide")

if "carro" not in st.session_state:
    st.session_state.carro = []

if "resultado" not in st.session_state:
    st.session_state.resultado = None

carro = st.session_state.carro

st.title("Tienda de Aitor")
#st.caption("Catálogo visual, carro de compra y reparto automático entre 5 impresoras Elegoo")
#comentamos el caption por que queda feo. 

# --- CATÁLOGO VISUAL ---
st.subheader("Catálogo de modelos 3D")
cols = st.columns(len(datos))

for idx, prod in enumerate(datos):
    with cols[idx]:
        st.markdown(f"### {prod.nombre}")
        st.write(f"**Precio:** {prod.precio:.2f} €")
        st.write(f"**Resina:** {prod.color_resina} ({prod.resina_total_ml} ml)")
        st.write(f"**Piezas:** {len(prod.partes)}")
        if st.button("Añadir al carro", key=f"add_{idx}_{prod.id_producto}"):
            agregar_al_carro(carro, copy.deepcopy(prod))
            st.rerun()

st.divider()

# --- CARRO DE LA COMPRA ----
st.subheader("Carro de la compra")

if not carro:
    st.info("El carro está vacío. Añade un modelo 3D desde el catálogo.")
else:
    total_euros, total_ml = calcular_total_carro(carro)
    st.write(f"**Total pedido:** {total_euros:.2f} € | **Resina necesaria:** {total_ml} ml")

    for i, prod in enumerate(carro):
        c_prod, c_del_prod = st.columns([4, 1])
        c_prod.markdown(f"**{prod.nombre}** — {prod.precio:.2f} € ({prod.resina_total_ml} ml)")
        if c_del_prod.button("Eliminar producto", key=f"del_prod_{i}_{prod.id_producto}"):
            carro.pop(i)
            st.rerun()

        if not prod.partes:
            st.warning("Este producto se ha quedado sin piezas en el carro.")
        else:
            for j, parte in enumerate(prod.partes):
                c1, c2 = st.columns([4, 1])
                c1.write(f"- Parte: {parte.nombre} ({parte.resina_ml} ml)")
                if c2.button("Quitar parte", key=f"del_parte_{i}_{j}_{prod.id_producto}"):
                    eliminar_parte_producto(carro, prod.id_producto, parte.nombre)
                    st.rerun()

    col_vaciar, col_confirmar = st.columns(2)
    with col_vaciar:
        if st.button("Vaciar carro"):
            vaciar_carro(carro)
            st.rerun()

    with col_confirmar:
        if st.button("Confirmar pedido e imprimir"):
            st.session_state.resultado = confirmar_pedido(carro, impresoras)
            st.rerun()

# --- PLAN DE PRODUCCIÓN (RESULTADO) ---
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