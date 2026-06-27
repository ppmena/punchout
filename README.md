# Catálogo Punchout OCI con FastAPI

Este proyecto es un servicio de catálogo punchout compatible con el estándar OCI (Open Catalog Interface), diseñado para integrarse con portales de compras como SAP, Ariba, etc.

## Características

- **Estándar OCI**: Retorno de artículos mediante campos `NEW_ITEM-DESCRIPTION[n]`, etc.
- **FastAPI**: Backend rápido y moderno.
- **Sesiones Seguras**: Uso de cookies firmadas para escalabilidad.
- **PostgreSQL**: Soporte completo para base de datos relacional.
- **Importación Excel**: Script para cargar hasta 1000 referencias desde archivos XLSX.
- **Frontend Moderno**: Interfaz con Tailwind CSS, buscador y carrito.

## Requisitos Previos

- Python 3.9 o superior.
- PostgreSQL (opcional, por defecto usa SQLite para pruebas rápidas).

## Instalación

1. **Clonar el repositorio** (o descargar los archivos).
2. **Crear un entorno virtual**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```
3. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configurar variables de entorno** (Opcional):
   Crea un archivo `.env` en la raíz:
   ```env
   DATABASE_URL=postgresql://usuario:password@localhost:5432/nombre_db
   SECRET_KEY=una_clave_muy_secreta
   ```

## Inicialización de Datos

Para cargar los productos de ejemplo (o tu propio Excel):

```bash
python seed.py
```
*Si tienes un archivo `articulos.xlsx`, asegúrate de que las columnas coincidan con las del modelo (ordernumber, title, price, etc.).*

## Ejecución del Servidor

```bash
uvicorn app.main:app --reload
```
El servicio estará disponible en `http://localhost:8000`.

## Cómo Probarlo (Simulación Punchout)

1. Accede a `http://localhost:8000/`. Verás un simulador del portal del cliente (SAP).
2. Introduce las credenciales por defecto:
   - **Usuario**: `cliente1`
   - **Password**: `password123`
   - **HOOK_URL**: Una URL de prueba (ej. `https://webhook.site/...` para inspeccionar el POST de retorno).
3. Haz clic en **"Hacer Punchout"**.
4. Navega por el catálogo, añade artículos al carrito.
5. Ve al carrito y pulsa **"Finalizar Compra"**.
6. El sistema te redirigirá automáticamente haciendo un POST con los datos OCI a la `HOOK_URL` que indicaste al principio.

## Estructura del Proyecto

- `app/main.py`: Lógica del servidor y rutas.
- `app/models.py`: Definición de tablas de base de datos.
- `app/templates/`: Plantillas HTML (Jinja2).
- `seed.py`: Script de carga inicial de datos.
- `requirements.txt`: Dependencias del proyecto.
