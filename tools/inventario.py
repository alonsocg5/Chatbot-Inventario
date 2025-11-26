import json
from tools.utils import cargar_inventario, guardar_inventario
from typing import Optional

# ==========================================================
#   TOOL: LEER PRODUCTO
# ==========================================================

def leer_producto(file_path: str, query: str) -> str:
    """
    Busca coincidencias por ID, nombre o categoría.
    """
    try:
        productos, _ = cargar_inventario(file_path)

        query_lower = query.lower()
        resultados = [
            p for p in productos
            if query_lower in str(p.get("id", "")).lower()
            or query_lower in p.get("nombre", "").lower()
            or query_lower in p.get("categoria", "").lower()
        ]

        if not resultados:
            return f"No se encontraron coincidencias con '{query}'."

        return json.dumps(resultados, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"Error al leer productos: {e}"


# ==========================================================
#   TOOL: AGREGAR PRODUCTO
# ==========================================================

def agregar_producto(file_path: str, id: int, nombre: str, precio: float, stock: int, categoria: str) -> str:
    """
    Crea un nuevo producto en el inventario.
    """
    try:
        productos, data = cargar_inventario(file_path)

        # Validar ID duplicado
        if any(int(p.get("id")) == int(id) for p in productos):
            return f"Error: ya existe un producto con ID {id}."

        nuevo_producto = {
            "id": int(id),
            "nombre": nombre,
            "precio": float(precio),
            "stock": int(stock),
            "categoria": categoria,
        }

        productos.append(nuevo_producto)
        data["productos"] = productos
        guardar_inventario(file_path, data)

        return (
            "Producto agregado correctamente:\n" +
            json.dumps(nuevo_producto, ensure_ascii=False, indent=2)
        )

    except Exception as e:
        return f"Error al agregar producto: {e}"


# ==========================================================
#   TOOL: ACTUALIZAR PRODUCTO
# ==========================================================

def actualizar_producto(file_path: str, id: int, nombre: Optional[str] = None, precio: Optional[float] = None, stock: Optional[int] = None,categoria: Optional[str] = None) -> str:
    """
    Actualiza uno o varios campos de un producto existente.
    """
    try:
        productos, data = cargar_inventario(file_path)

        producto = next((p for p in productos if int(p.get("id")) == int(id)), None)

        if not producto:
            return f"No existe ningún producto con ID {id}."

        cambios = {}

        if nombre is not None:
            cambios["nombre"] = nombre
            producto["nombre"] = nombre

        if precio is not None:
            cambios["precio"] = float(precio)
            producto["precio"] = float(precio)

        if stock is not None:
            cambios["stock"] = int(stock)
            producto["stock"] = int(stock)

        if categoria is not None:
            cambios["categoria"] = categoria
            producto["categoria"] = categoria

        if not cambios:
            return f"No se especificaron campos a actualizar para el producto {id}."

        data["productos"] = productos
        guardar_inventario(file_path, data)

        return (
            f"Producto {id} actualizado correctamente:\n" +
            json.dumps(cambios, ensure_ascii=False, indent=2)
        )

    except Exception as e:
        return f"Error al actualizar producto: {e}"


# ==========================================================
#   TOOL: ACTUALIZAR STOCK (ATAJO)
# ==========================================================

def actualizar_stock(file_path: str, id: int, stock: int) -> str:
    """
    Actualiza únicamente el stock del producto.
    """
    try:
        return actualizar_producto(file_path, id=id, stock=stock)
    except Exception as e:
        return f"Error al actualizar stock: {e}"
