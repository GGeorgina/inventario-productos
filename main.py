#_Importaciones
import sqlite3
import os
from colorama import Fore, init, Style
from datetime import datetime

#_Configuración:
RUTA_DB="inventario.db"
CARPETA_LOGS="logs"
RUTA_LOGS=f"{CARPETA_LOGS}/inventario.log"

#creo la carpeta y utilizo makedirs porque si existe no la vuelve a crear.
os.chdir(r"C:\Users\German\Desktop\Georgi\Programacion_Talento_Tech\Proyecto_entrega")
os.makedirs(CARPETA_LOGS, exist_ok=True)

def registrar_log(nivel, msj):
    """agregga una linea al archivo .log"""
    fecha_hora=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea=f"{fecha_hora} | {nivel} | {msj}|\n"
    with open(RUTA_LOGS,"a", encoding="utf-8") as archivo:
        archivo.write(linea)

#_Mensajes con colorama

def mostrar_exito(texto):
    print(Fore.GREEN+f"✓ {texto}") #Producto ingresado correctamente

def mostrar_error(texto):
    print(Fore.RED+f"✗ {texto}")

def mostrar_aviso(texto):
    print(Fore.YELLOW+f"! {texto}")

def mostrar_titulo(texto):
    print()
    print(Fore.CYAN + Style.BRIGHT+f"==={texto}===")

#_Base de datos

def ejecutar_consulta(sql,parametros=(), traer_datos=False):
    conexion=sqlite3.connect(RUTA_DB)
    try:
        cursor=conexion.cursor()
        cursor.execute(sql,parametros)

        if traer_datos:
            return cursor.fetchall()

        conexion.commit()
        return cursor.rowcount
    except sqlite3.Error as error:
        mostrar_error(f"Error en la base de datos: {error}")
        registrar_log("Error", f"Base de datos{error}")
        return [] if traer_datos else 0
    finally:
        conexion.close()

def crear_tabla():
    sql="""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT
        )    
    """
    ejecutar_consulta(sql)
    registrar_log("INFO", "Programa iniciado. Tabla 'Productos' verificado")

#_Validaciones
def pedir_texto(mensaje,obligatorio=True, actual=None):
    while True:
        if actual is not None:
            texto=input(f"{mensaje}[{actual}]: ").strip().capitalize()
            if texto== "":
                return actual
        else:     
            texto=input(f"{mensaje}: ").strip().capitalize()
        
        if texto=="" and obligatorio:
            mostrar_error("Este campo no puede estar vacio.")
            continue
        if texto.isdigit():
            mostrar_error("No puede ingresar solamente números")
            continue
        return texto


def pedir_entero(mensaje, actual=None):
    while True:
        if actual is not None:
            texto=input(f"{mensaje} [{actual}]:").strip()
            if texto =="":
                return actual
        else:
            texto=input(f"{mensaje}: ").strip()
        try:
            numero=int(texto)
            if numero<0:
                mostrar_error("El número no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingrese un número entero positivo.")

def pedir_decimal (mensaje, actual=None):
    while True:
        if actual is not None:
            texto=input(f"{mensaje} [{actual}]:").strip()
            if texto=="":
                return actual
        else:
            texto=input(f"{mensaje}").strip()
        try:
            numero=float(texto.replace(",","."))
            if numero<0:
                mostrar_error("El numero no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingrese un número válido (ej: 12.3).")


def confirmar(mensaje):
    respuesta=input(f"{mensaje} (s/n): " ).strip().lower()
    return respuesta=="s"

#_logica Crud (Create/Read/Update/Delete)

#_Mostrar Productos (Read)
def mostrar_tabla(productos):
    if not productos:
        mostrar_aviso("No hay productos para mostrar")
        return
    encabezado=f"{'ID':<5}{'NOMBRE':<22}{'CANT.':<8}{'PRECIO':<12}{'CATEGORIA':<16} DESCRIPCION"
    print(Fore.MAGENTA + Style.BRIGHT+encabezado)
    print(Fore.MAGENTA + "-"*85)

    for producto in productos:
        id_, nombre, descripcion, cantidad, precio, categoria=producto
        print(
            f"{id_:<15}{nombre:<22}{cantidad:<8}"
            f"${precio:<11.2f}{(categoria or ' ')[:14]:<16}{descripcion}"
        )
    print(Fore.MAGENTA + "-"*85)
    print(f"Total:{len(productos)} producto(s)")

def obtener_producto_por_id (id_producto):
    resultado=ejecutar_consulta(
        "SELECT * FROM productos where id=?",(id_producto,), traer_datos=True)
    return resultado[0] if resultado else None

#_Funcionalidades
#(Create)

def registrar_producto():
    mostrar_titulo("Registrar producto")
    nombre=pedir_texto("Nombre del producto")
    descripcion=pedir_texto("Descripción (opcional)", obligatorio=False)
    cantidad=pedir_entero("Cantidad (Ingrese un número positivo)")
    precio=pedir_decimal("Ingrese el precio del producto por unidad (puede incluir número con decimales) ")
    categoria=pedir_texto("Ingrese la categoría del producto (opcional)", obligatorio=False)

    sql="""
    INSERT INTO productos(nombre, descripcion,cantidad, precio,categoria)
    VALUES (?,?,?,?,?)
    """
    filas=ejecutar_consulta(sql, (nombre, descripcion, cantidad, precio, categoria))
    if filas>0:
        mostrar_exito(f"Producto'{nombre}' registrado correctamente.")
        registrar_log("INFO",f"Producto registrado: {nombre} (cant:{cantidad}, precio:{precio})")
#(Read)
def ver_productos():
    mostrar_titulo("Listado de productos en stock")
    productos=ejecutar_consulta("SELECT * FROM productos ORDER BY ID", traer_datos=True)
    mostrar_tabla(productos)
    registrar_log("INFO", "Se consultó el listado de productos disponibles")
#(updated)
def actualizar_producto():
    mostrar_titulo("Actualización de stock de productos")
    print("Inventario actual de productos")
    productos=ejecutar_consulta("SELECT * FROM productos ORDER BY ID", traer_datos=True)
    mostrar_tabla(productos)
    id_producto=pedir_entero("Ingrese el Id del producto a actualizar")
    producto=obtener_producto_por_id(id_producto)

    if producto is None:
        mostrar_error("No existe un producto con el id ingresado")
        return
    _, nombre, descripcion, cantidad, precio, categoria = producto

    mostrar_aviso("Presioná Enter para mantener el valor actual.")
    nuevo_nombre = pedir_texto("Nombre", actual=nombre)
    nueva_descripcion = pedir_texto("Descripción", actual=descripcion or "")
    nueva_cantidad = pedir_entero("Cantidad", actual=cantidad)
    nuevo_precio = pedir_decimal("Precio", actual=precio)
    nueva_categoria = pedir_texto("Categoría", actual=categoria or "")

    sql = """
        UPDATE productos
        SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
        WHERE id = ?
    """
    filas = ejecutar_consulta(sql, (nuevo_nombre, nueva_descripcion, nueva_cantidad, nuevo_precio, nueva_categoria, id_producto))
    if filas > 0:
        mostrar_exito("Producto actualizado correctamente.")
        registrar_log("INFO", f"Producto actualizado: ID {id_producto} ({nuevo_nombre})")
#(delete)
def eliminar_producto():
    mostrar_titulo("Eliminar producto")
    id_producto = pedir_entero("ID del producto a eliminar")
    producto = obtener_producto_por_id(id_producto)

    if producto is None:
        mostrar_error("No existe un producto a eliminar con el id ingresado")
        return

    mostrar_tabla([producto])
    if not confirmar("¿Seguro que querés eliminarlo?"):
        mostrar_aviso("Eliminación cancelada.")
        return

    filas = ejecutar_consulta("DELETE FROM productos WHERE id = ?", (id_producto,))
    if filas > 0:
        mostrar_exito("Producto eliminado correctamente.")
        registrar_log("WARNING", f"Producto eliminado: ID {id_producto} ({producto[1]}- {datetime.now().strftime("%Y-%m-%d %H:%M:%S")})")
      

def buscar_producto():
    contador=0
    max_intentos=4
    while contador<max_intentos:
        print("Opciones de búsqueda de producto: \n 1- ID \n 2- Nombre")
        opcion_seleccionada=pedir_entero("Ingrese la opción de búsqueda a aplicar: ")
        if opcion_seleccionada==1:
            id_buscado=pedir_entero("Ingrese el ID del producto a buscar")
            prod_id=obtener_producto_por_id(id_buscado) 
            if not prod_id:
                mostrar_aviso("No se encuentra el ID ingresado")
                return
            mostrar_tabla([prod_id])

        elif opcion_seleccionada==2:
            mostrar_titulo("Ingrese el nombre del producto que desea buscar")
            nombre=pedir_texto("nombre")
            sql="""SELECT * FROM productos WHERE nombre like ?"""
            busqueda=ejecutar_consulta(sql,(f"%{nombre}%",),traer_datos=True)
            if not busqueda:
                mostrar_aviso("No se encontró el producto ingresado")
                return
            mostrar_tabla(busqueda)
        else: 
            contador+=1
            mostrar_error(f"La opción ingresada no es correcta. Intento {contador} de {max_intentos}")
        mostrar_aviso ("Has alcanzo el límite de intentos. Verifique el Id/nombre a ingresar")
    
def reporte_productos_bajos():
    print("Disponibilidad de productos: ")
    stock=pedir_entero("Ingrese la cantidad por producto a consultar.")
    sql="""SELECT * FROM productos WHERE cantidad<? ORDER BY cantidad """
    disponibles=ejecutar_consulta(sql,(stock,),traer_datos=True)
    mostrar_tabla(disponibles)



def mostrar_menu():
    print()
    print(Fore.MAGENTA + Style.BRIGHT + "╔══════════════════════════════════╗")
    print(Fore.MAGENTA + Style.BRIGHT + "║       SISTEMA DE INVENTARIO      ║")
    print(Fore.MAGENTA + Style.BRIGHT + "╚══════════════════════════════════╝")
    print("1. Registrar producto")
    print("2. Ver productos")
    print("3. Actualizar producto")
    print("4. Eliminar producto")
    print("5. Buscar_producto")
    print("6. Reporte: productos de baja disponibilidad")
    print("0. Salir")

def main():
    crear_tabla()
    acciones = {
        "1": registrar_producto, "2": ver_productos, "3": actualizar_producto,
        "4": eliminar_producto, "5":buscar_producto, "6": reporte_productos_bajos
    }

    while True:
        mostrar_menu()
        opcion = input("Elegí una opción: ").strip()
        if opcion == "0":
            registrar_log("INFO", "Programa finalizado.")
            print(Fore.CYAN + "¡Hasta luego!")
            break
        elif opcion in acciones:
            acciones[opcion]()
        else:
            mostrar_error("Opción inválida. Probá de nuevo.")


if __name__ == "__main__":
    main()



#condición para ejecutar ente módulo como módulo principal (que no ingrese en loop)

