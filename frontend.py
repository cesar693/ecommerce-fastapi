import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(page_title="Panel Admin - Ecommerce", layout="wide")
st.title("🛍️ Panel de Administración - Ecommerce")

# Inicializar variables de sesión para el Token JWT
if "token" not in st.session_state:
    st.session_state["token"] = None
if "es_admin" not in st.session_state:
    st.session_state["es_admin"] = False
if "usuario" not in st.session_state:
    st.session_state["usuario"] = None

# ==========================================
# BARRA LATERAL: AUTENTICACIÓN
# ==========================================
st.sidebar.header("🔐 Autenticación")

if not st.session_state["token"]:
    email = st.sidebar.text_input("Correo electrónico", value="admin@test.com")
    password = st.sidebar.text_input("Contraseña", type="password", value="password123")
    
    if st.sidebar.button("Iniciar Sesión"):
        response = requests.post(
            f"{API_URL}/auth/login",
            data={"username": email, "password": password}
        )
        if response.status_code == 200:
            token = response.json()["access_token"]
            st.session_state["token"] = token
            
            # Obtener datos del perfil
            headers = {"Authorization": f"Bearer {token}"}
            me_resp = requests.get(f"{API_URL}/auth/usuarios/me", headers=headers)
            if me_resp.status_code == 200:
                user_data = me_resp.json()
                st.session_state["usuario"] = user_data.get("email")
                st.session_state["es_admin"] = user_data.get("es_admin", False)
            st.sidebar.success("¡Sesión iniciada con éxito!")
            st.rerun()
        else:
            st.sidebar.error("Credenciales incorrectas")
else:
    st.sidebar.write(f"Conectado como: **{st.session_state['usuario']}**")
    rol = "Administrador" if st.session_state["es_admin"] else "Cliente"
    st.sidebar.info(f"Rol: **{rol}**")
    
    if st.sidebar.button("Cerrar Sesión"):
        st.session_state["token"] = None
        st.session_state["es_admin"] = False
        st.session_state["usuario"] = None
        st.rerun()

# ==========================================
# PESTAÑAS PRINCIPALES DE GESTIÓN
# ==========================================
tab_productos, tab_categorias, tab_nuevo_producto, tab_carrito, tab_pedidos = st.tabs([
    "📦 Catálogo de Productos", 
    "🏷️ Categorías", 
    "➕ Agregar Producto",
    "🛒 Mi Carrito",
    "📜 Mis Pedidos"
])

# --- Pestaña 1: Ver Catálogo y Añadir al Carrito ---
with tab_productos:
    st.subheader("Listado de Productos en Base de Datos")
    res = requests.get(f"{API_URL}/productos")
    if res.status_code == 200:
        productos = res.json()
        if productos:
            st.dataframe(productos, use_container_width=True)
            
            # Sección para agregar al carrito
            if st.session_state["token"]:
                st.divider()
                st.subheader("Añadir producto al carrito")
                
                prod_opciones = {f"{p['nombre']} (${p['precio']})": p["id"] for p in productos if p.get("en_stock")}
                
                if prod_opciones:
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        prod_seleccionado = st.selectbox("Seleccionar producto", options=list(prod_opciones.keys()))
                    with col2:
                        cantidad_prod = st.number_input("Cantidad", min_value=1, value=1, step=1)
                    with col3:
                        st.write("")
                        st.write("")
                        if st.button("🛒 Agregar al Carrito"):
                            headers = {"Authorization": f"Bearer {st.session_state['token']}"}
                            payload = {
                                "producto_id": prod_opciones[prod_seleccionado],
                                "cantidad": cantidad_prod
                            }
                            resp = requests.post(f"{API_URL}/carrito/items", json=payload, headers=headers)
                            if resp.status_code in [200, 201]:
                                st.toast("¡Producto añadido al carrito!")
                                st.rerun()
                            else:
                                st.error(f"Error al agregar: {resp.text}")
        else:
            st.info("No hay productos registrados en el sistema.")
    else:
        st.error("Error al conectar con la API de FastAPI.")

# --- Pestaña 2: Ver / Crear Categorías ---

with tab_categorias:
    # Si es Administrador, mostramos dos columnas (Lista y Formulario de Creación)
    if st.session_state["es_admin"]:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Categorías Existentes")
            res_cat = requests.get(f"{API_URL}/categorias")
            if res_cat.status_code == 200:
                categorias = res_cat.json()
                st.dataframe(categorias, use_container_width=True)
                
        with col2:
            st.subheader("Nueva Categoría")
            nueva_cat_nombre = st.text_input("Nombre de la Categoría")
            if st.button("Guardar Categoría"):
                if nueva_cat_nombre.strip():
                    headers = {"Authorization": f"Bearer {st.session_state['token']}"}
                    resp = requests.post(
                        f"{API_URL}/categorias",
                        json={"nombre": nueva_cat_nombre},
                        headers=headers
                    )
                    if resp.status_code in [200, 201]:
                        st.toast("Categoría agregada correctamente.")
                        st.rerun()
                    else:
                        st.error(f"Error al registrar la categoría: {resp.text}")
                else:
                    st.warning("Escribe un nombre válido.")

    # Si es un Cliente (o invitado), solo mostramos la lista de categorías en ancho completo
    else:
        st.subheader("Categorías Existentes")
        res_cat = requests.get(f"{API_URL}/categorias")
        if res_cat.status_code == 200:
            categorias = res_cat.json()
            st.dataframe(categorias, use_container_width=True)
        else:
            st.error("Error al cargar categorías.")

# --- Pestaña 3: Crear Producto (Ruta Protegida por Admin) ---
with tab_nuevo_producto:
    st.subheader("Registrar un Nuevo Producto")

    if not st.session_state["token"]:
        st.warning("⚠️ Debes iniciar sesión en la barra lateral para agregar productos.")
    elif not st.session_state["es_admin"]:
        st.error("🚫 Solo los usuarios con rol de Administrador pueden agregar productos.")
    else:
        res_cat = requests.get(f"{API_URL}/categorias")
        categorias_dict = {}
        if res_cat.status_code == 200:
            for cat in res_cat.json():
                categorias_dict[cat["nombre"]] = cat["id"]

        if not categorias_dict:
            st.info("Crea al menos una categoría primero.")
        else:
            with st.form("form_producto", clear_on_submit=True):
                nombre_prod = st.text_input("Nombre del Producto")
                precio_prod = st.number_input("Precio ($)", min_value=0.0, step=1.0, value=0.0)
                descuento_prod = st.number_input("Descuento ($)", min_value=0.0, step=1.0, value=0.0)
                en_stock_prod = st.checkbox("¿En Stock?", value=True)
                categoria_sel = st.selectbox("Categoría", options=list(categorias_dict.keys()))

                enviar = st.form_submit_button("Crear Producto")
                if enviar:
                    if not nombre_prod.strip():
                        st.warning("El nombre del producto no puede estar vacío.")
                    else:
                        payload = {
                            "nombre": nombre_prod,
                            "precio": precio_prod,
                            "en_stock": en_stock_prod,
                            "categoria_id": categorias_dict[categoria_sel],
                            "descuento": descuento_prod
                        }
                        headers = {"Authorization": f"Bearer {st.session_state['token']}"}
                        prod_resp = requests.post(
                            f"{API_URL}/productos",
                            json=payload,
                            headers=headers
                        )

                        if prod_resp.status_code in [200, 201]:
                            st.toast(f"✅ Producto '{nombre_prod}' registrado con éxito!")
                            st.rerun()
                        else:
                            st.error(f"Error al crear producto: {prod_resp.text}")

# --- Pestaña 4: Carrito de Compras ---
with tab_carrito:
    st.subheader("Tu Carrito de Compras")
    if not st.session_state["token"]:
        st.warning("Inicia sesión para ver tu carrito.")
    else:
        headers = {"Authorization": f"Bearer {st.session_state['token']}"}
        resp = requests.get(f"{API_URL}/carrito", headers=headers)
        if resp.status_code == 200:
            carrito = resp.json()
            items = carrito.get("items", [])
            
            if not items:
                st.info("Tu carrito está vacío.")
            else:
                total_estimado = 0.0
                for item in items:
                    prod = item["producto"]
                    precio_real = prod["precio"] - (prod.get("descuento") or 0.0)
                    subtotal = precio_real * item["cantidad"]
                    total_estimado += subtotal
                    
                    st.write(f"• **{prod['nombre']}** — Cantidad: {item['cantidad']} | Precio unitario: ${precio_real:.2f} | Subtotal: **${subtotal:.2f}**")
                
                st.divider()
                st.markdown(f"### Total a pagar: `${total_estimado:.2f}`")
                
                if st.button("💳 Realizar Pedido (Checkout)"):
                    resp_checkout = requests.post(f"{API_URL}/pedidos/checkout", headers=headers)
                    if resp_checkout.status_code in [200, 201]:
                        st.toast("🎉 ¡Pedido realizado con éxito!")
                        st.rerun()
                    else:
                        st.error(f"Error al procesar el pedido: {resp_checkout.text}")
        else:
            st.error("Error al cargar el carrito.")

# --- Pestaña 5: Mis Pedidos ---
with tab_pedidos:
    st.subheader("Historial de Pedidos")
    if not st.session_state["token"]:
        st.warning("Inicia sesión para ver tu historial de pedidos.")
    else:
        headers = {"Authorization": f"Bearer {st.session_state['token']}"}
        resp = requests.get(f"{API_URL}/pedidos", headers=headers)
        if resp.status_code == 200:
            pedidos = resp.json()
            if not pedidos:
                st.info("Aún no tienes pedidos realizados.")
            else:
                for p in pedidos:
                    fecha = p.get("fecha_creacion", "")[:19].replace("T", " ")
                    st.write(f"📦 **Pedido #{p['id']}** | Fecha: `{fecha}` | Estado: `{p['estado']}` | Total: **${p['total']:.2f}**")
                    st.divider()
        else:
            st.error("Error al cargar pedidos.")