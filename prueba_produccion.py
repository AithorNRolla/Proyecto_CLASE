# Aquí vamos a meter la impresora 3D y la lógica base de producción/carro.

##############################################################################################################################
# BLOQUE 1: MODELOS POO-
class Impresora3D:
    def __init__(self, nombre: str, modelo: str, tamanio: str, max_x: float, max_y: float, max_z: float):
        self.nombre = nombre
        self.modelo = modelo
        self.tamanio = tamanio  # "pequena", "mediana", "grande"
        self.max_x = max_x
        self.max_y = max_y
        self.max_z = max_z

    def cabe_pieza(self, ancho_mm: float, fondo_mm: float, alto_mm: float) -> bool:
        return (
            ancho_mm <= self.max_x
            and fondo_mm <= self.max_y
            and alto_mm <= self.max_z
        )


class Parte3D:
    def __init__(self, nombre: str, ancho_mm: float, fondo_mm: float, alto_mm: float, resina_ml: float):
        self.nombre = nombre
        self.ancho_mm = ancho_mm
        self.fondo_mm = fondo_mm
        self.alto_mm = alto_mm
        self.resina_ml = resina_ml

    @property
    def resina_ml(self) -> float:
        return self._resina_ml

    @resina_ml.setter
    def resina_ml(self, valor: float):
        if valor <= 0:
            raise ValueError("La resina necesaria debe ser mayor que 0 ml.")
        self._resina_ml = valor


class Producto3D:
    def __init__(self, id_producto: int, nombre: str, precio: float, color_resina: str, partes: list[Parte3D]):
        self.id_producto = id_producto
        self.nombre = nombre
        self.precio = precio
        self.color_resina = color_resina
        self.partes = partes

    @property
    def precio(self) -> float:
        return self._precio

    @precio.setter
    def precio(self, valor: float):
        if valor < 0:
            raise ValueError("El precio no puede ser negativo.")
        self._precio = valor

    @property
    def es_multiparte(self) -> bool:
        return len(self.partes) > 1

    @property
    def resina_total_ml(self) -> float:
        return sum(parte.resina_ml for parte in self.partes)


##############################################################################################################################
# BLOQUE 2: FLOTA DE 5 IMPRESORAS ELEGOO Y CATÁLOGO BASE
impresora_pequena = Impresora3D(
    nombre="Elegoo Pequena 1",
    modelo="Mars 4 Ultra",
    tamanio="pequena",
    max_x=153.36,
    max_y=77.76,
    max_z=165.00,
)

impresora_mediana_1 = Impresora3D(
    nombre="Elegoo Mediana 1",
    modelo="Saturn 4 Ultra 16K",
    tamanio="mediana",
    max_x=211.68,
    max_y=118.37,
    max_z=220.00,
)

impresora_mediana_2 = Impresora3D(
    nombre="Elegoo Mediana 2",
    modelo="Saturn 4 Ultra 16K",
    tamanio="mediana",
    max_x=211.68,
    max_y=118.37,
    max_z=220.00,
)

impresora_mediana_3 = Impresora3D(
    nombre="Elegoo Mediana 3",
    modelo="Saturn 4 Ultra 16K",
    tamanio="mediana",
    max_x=211.68,
    max_y=118.37,
    max_z=220.00,
)

impresora_grande = Impresora3D(
    nombre="Elegoo Grande 1",
    modelo="Jupiter 2",
    tamanio="grande",
    max_x=302.00,
    max_y=162.00,
    max_z=300.00,
)

impresoras = [
    impresora_pequena,
    impresora_mediana_1,
    impresora_mediana_2,
    impresora_mediana_3,
    impresora_grande,
]

datos = [
    Producto3D(
        id_producto=1,
        nombre="Soporte auriculares minimalista",
        precio=18.50,
        color_resina="Space Grey",
        partes=[
            Parte3D("Soporte completo", ancho_mm=110.0, fondo_mm=70.0, alto_mm=140.0, resina_ml=145.0),
        ],
    ),
    Producto3D(
        id_producto=2,
        nombre="Busto coleccionable articulado",
        precio=49.00,
        color_resina="Vanilla",
        partes=[
            Parte3D("Peana base", ancho_mm=180.0, fondo_mm=105.0, alto_mm=35.0, resina_ml=120.0),
            Parte3D("Torso", ancho_mm=130.0, fondo_mm=75.0, alto_mm=150.0, resina_ml=210.0),
            Parte3D("Brazo izquierdo", ancho_mm=70.0, fondo_mm=60.0, alto_mm=130.0, resina_ml=65.0),
            Parte3D("Brazo derecho", ancho_mm=70.0, fondo_mm=60.0, alto_mm=130.0, resina_ml=65.0),
            Parte3D("Cabeza", ancho_mm=85.0, fondo_mm=80.0, alto_mm=95.0, resina_ml=50.0),
        ],
    ),
]


##############################################################################################################################
# BLOQUE 3: REPARTO DE PARTES ENTRE IMPRESORAS
def elegir_impresora(parte: Parte3D, lista_impresoras: list[Impresora3D], carga_ml: dict[str, float]) -> Impresora3D | None:
    candidatas = [
        imp for imp in lista_impresoras
        if imp.cabe_pieza(parte.ancho_mm, parte.fondo_mm, parte.alto_mm)
    ]
    if not candidatas:
        return None
    return min(candidatas, key=lambda imp: carga_ml[imp.nombre])


def planificar_producto(producto: Producto3D, lista_impresoras: list[Impresora3D]) -> dict:
    carga_ml = {imp.nombre: 0.0 for imp in lista_impresoras}
    asignaciones = []

    for parte in producto.partes:
        imp_elegida = elegir_impresora(parte, lista_impresoras, carga_ml)
        if imp_elegida is not None:
            carga_ml[imp_elegida.nombre] += parte.resina_ml
            nombre_imp = imp_elegida.nombre
            modelo_imp = imp_elegida.modelo
        else:
            nombre_imp = "SIN IMPRESORA"
            modelo_imp = "N/A"

        asignaciones.append({
            "parte": parte.nombre,
            "impresora": nombre_imp,
            "modelo": modelo_imp,
            "resina_ml": parte.resina_ml,
        })

    return {
        "producto": producto.nombre,
        "es_multiparte": producto.es_multiparte,
        "resina_total_ml": producto.resina_total_ml,
        "asignaciones": asignaciones,
        "resina_por_impresora": carga_ml,
    }


##############################################################################################################################
# BLOQUE 4: CARRO DE LA COMPRA Y CONFIRMACIÓN DE PEDIDO
def agregar_al_carro(lista_carro: list[Producto3D], producto: Producto3D) -> None:
    lista_carro.append(producto)


def calcular_total_carro(lista_carro: list[Producto3D]) -> tuple[float, float]:
    total_precio = sum(prod.precio for prod in lista_carro)
    total_resina_ml = sum(prod.resina_total_ml for prod in lista_carro)
    return total_precio, total_resina_ml


def eliminar_producto_carro(lista_carro: list[Producto3D], id_producto: int) -> bool:
    for i, prod in enumerate(lista_carro):
        if prod.id_producto == id_producto:
            lista_carro.pop(i)
            return True
    return False


def eliminar_parte_producto(lista_carro: list[Producto3D], id_producto: int, nombre_parte: str) -> bool:
    for prod in lista_carro:
        if prod.id_producto == id_producto:
            for j, parte in enumerate(prod.partes):
                if parte.nombre == nombre_parte:
                    prod.partes.pop(j)
                    return True
    return False


def vaciar_carro(lista_carro: list[Producto3D]) -> None:
    lista_carro.clear()


def confirmar_pedido(lista_carro: list[Producto3D], lista_impresoras: list[Impresora3D]) -> dict:
    if not lista_carro:
        return {
            "estado": "vacio",
            "total_precio": 0.0,
            "resina_total_pedido_ml": 0.0,
            "planes_productos": [],
            "resina_por_impresora": {imp.nombre: 0.0 for imp in lista_impresoras},
        }

    total_precio, total_resina_ml = calcular_total_carro(lista_carro)
    carga_global_ml = {imp.nombre: 0.0 for imp in lista_impresoras}
    planes_productos = []

    for prod in lista_carro:
        plan_prod = planificar_producto(prod, lista_impresoras)
        for imp_nombre, ml in plan_prod["resina_por_impresora"].items():
            carga_global_ml[imp_nombre] += ml
        planes_productos.append(plan_prod)

    vaciar_carro(lista_carro)

    return {
        "estado": "confirmado",
        "total_precio": total_precio,
        "resina_total_pedido_ml": total_resina_ml,
        "planes_productos": planes_productos,
        "resina_por_impresora": carga_global_ml,
    }


##############################################################################################################################
# PRUEBAS DE CONSOLA (SOLO SE EJECUTAN AL LANZAR ESTE ARCHIVO DIRECTAMENTE)
if __name__ == "__main__":
    resultado_cabe = impresora_pequena.cabe_pieza(140.0, 80.0, 100.0)
    print("Cabe en Mars 4 Ultra (140x80x100 mm):", resultado_cabe)

    for producto in datos:
        print(
            f"- {producto.nombre} | Multiparte: {producto.es_multiparte} | "
            f"Partes: {len(producto.partes)} | Resina total: {producto.resina_total_ml} ml | "
            f"Color: {producto.color_resina}"
        )

    plan_busto = planificar_producto(datos[1], impresoras)
    print("\n--- PLAN DE PRODUCCIÓN (BUSTO) ---")
    for item in plan_busto["asignaciones"]:
        print(f"  * {item['parte']} -> {item['impresora']} ({item['modelo']}) | {item['resina_ml']} ml")

    carro: list[Producto3D] = []
    agregar_al_carro(carro, datos[0])
    agregar_al_carro(carro, datos[1])
    total_euros, total_ml = calcular_total_carro(carro)
    print(f"\n--- CARRO INICIAL ---\nProductos: {len(carro)} | Total: {total_euros:.2f} € | Resina: {total_ml} ml")

    resultado = confirmar_pedido(carro, impresoras)
    print("\n--- PEDIDO CONFIRMADO ---")
    print("Estado:", resultado["estado"], "| Total:", f"{resultado['total_precio']:.2f} €")
    print("Resina total pedido:", resultado["resina_total_pedido_ml"], "ml")
    print("Productos restantes en carro:", len(carro))