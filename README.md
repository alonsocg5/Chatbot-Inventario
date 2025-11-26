# 🧩 Chatbot de Control de Inventario con un agente IA

Este proyecto implementa un **asistente inteligente de inventario**, capaz de:

- Consultar productos dentro de un archivo JSON  
- Filtrar por la información disponible de cada producto (nombre, categoría, ID...)  
- Actualizar precios, stock, nombres y categorías  
- Crear nuevos productos  
- Guardar los cambios en el archivo JSON  
- Mantener conversaciones naturales gracias a un modelo GPT integrado  
- Ejecutar herramientas internas (tools) desde el modelo para manipular datos reales  

Todo ello a través de una **interfaz web en Streamlit**.

---

## 🚀 Tecnologías utilizadas

- **Python 3.12+**
- **Streamlit** — interfaz del chatbot  
- **OpenAI SDK** — conexión con el modelo GPT  
- **GitHub Models** — hosting del modelo (GPT-4.1)  
- **dotenv** — gestión segura del token  
- **JSON** — estructura del inventario  
- **Herramientas (tools)** personalizadas para CRUD

---

## 📁 Estructura del proyecto
```
📦 Proyecto
 ┣ 📁 tools/
 │   ┣ inventario.py          # Herramientas CRUD del inventario
 │   ┗ utils.py               # Utilidades
 ┣ 🧠 AgenteInventario.py     # Lógica del agente y conexión con GPT
 ┣ 💬 interfaz.py             # Interfaz web en Streamlit
 ┣ 📄 productos.json          # Inventario editable
 ┣ 🔐 .env                    # Token del modelo (ignorado por Git)
 ┗ 📄 .gitignore
```

---

## ⚙️ Funcionalidades del Chatbot

- **Consultar información de los productos**
- **Actualizar los campos de los productos (nombre, precio, stock o categoría)**
- **Crear productos nuevos proporcionandole la información**


---

## ▶️ Ejecución del Chatbot

- **Ejecución en Streamlit**
```
streamlit run interfaz.py
```
Esto abrirá el chatbot en tu navegador:
```
http://localhost:8501
```
- **Ejecución del chatbot local**: Eejcutar el archivo AgenteLocal.py para la ejecución del chatbot en consola.
