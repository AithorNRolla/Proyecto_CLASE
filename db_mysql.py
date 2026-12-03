import mysql.connector
from prueba_produccion import Impresora3D, Parte3D, Producto3D

config_db = {
    "host": "10.95.146.206",
    "port": 3306,  # OJITO CON LA IP QUE TENEMOS QUE RECORDARLA, QUIZÁS HAYA QUE CAMBIARLA!!!!
    "user": "root",
    "password": "root",
    "database": "tienda_aitor",
}


def obtener_conexion_mysql(cfg=config_db):
    return mysql.connector.connect(
        host=cfg["host"],
        port=cfg.get("port", 3306),
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
    )


def cargar_impresoras_mysql(cfg=config_db):
    impresoras_db = []
    conn = obtener_conexion_mysql(cfg)
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT nombre, modelo, tamanio, max_x, max_y, max_z FROM impresoras ORDER BY id_impresora"
        )
        for fila in cursor.fetchall():
            impresoras_db.append(
                Impresora3D(
                    nombre=fila["nombre"],
                    modelo=fila["modelo"],
                    tamanio=fila["tamanio"],
                    max_x=float(fila["max_x"]),
                    max_y=float(fila["max_y"]),
                    max_z=float(fila["max_z"]),
                )
            )
        cursor.close()
    finally:
        conn.close()
    return impresoras_db


def cargar_productos_mysql(cfg=config_db):
    productos_db = []
    conn = obtener_conexion_mysql(cfg)
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                id_producto,
                nombre,
                precio,
                color_resina,
                catalogo,
                descripcion,
                material,
                imagen_principal,
                imagen_2,
                imagen_3
            FROM productos
            ORDER BY id_producto
            """
        )
        filas_productos = cursor.fetchall()

        cursor_partes = conn.cursor(dictionary=True)
        for p in filas_productos:
            cursor_partes.execute(
                """
                SELECT nombre, ancho_mm, fondo_mm, alto_mm, resina_ml
                FROM partes_producto
                WHERE id_producto = %s
                ORDER BY id_parte
                """,
                (p["id_producto"],),
            )
            partes_obj = [
                Parte3D(
                    nombre=pt["nombre"],
                    ancho_mm=float(pt["ancho_mm"]),
                    fondo_mm=float(pt["fondo_mm"]),
                    alto_mm=float(pt["alto_mm"]),
                    resina_ml=float(pt["resina_ml"]),
                )
                for pt in cursor_partes.fetchall()
            ]

            prod_obj = Producto3D(
                id_producto=p["id_producto"],
                nombre=p["nombre"],
                precio=float(p["precio"]),
                color_resina=p["color_resina"],
                partes=partes_obj,
            )
            prod_obj.catalogo = p.get("catalogo") or "General"
            prod_obj.descripcion = p.get("descripcion") or ""
            prod_obj.material = (
                p.get("material")
                or f"Resina ELEGOO 8K Water-Washable ABS-Like ({p['color_resina']})"
            )
            prod_obj.imagen_principal = p.get("imagen_principal") or ""
            prod_obj.imagen_2 = p.get("imagen_2") or ""
            prod_obj.imagen_3 = p.get("imagen_3") or ""

            productos_db.append(prod_obj)

        cursor_partes.close()
        cursor.close()
    finally:
        conn.close()
    return productos_db