![alt text](image-1.png)
# GrowShop Manager

Proyecto de clase hecho con Django para gestionar una tienda tipo growshop.

## Que incluye

- Catalogo de productos.
- Catalogo de proveedores.
- Pedidos con lineas de pedido.
- Registro, login y logout.
- Pagina de estadisticas con graficos.
- Inicio (`/`) con enlaces rapidos.

## Tecnologias

- Python 3.13
- Django 6.0.1
- SQLite
- Chart.js

## Como arrancar

1. (Opcional) Crear entorno virtual:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Instalar Django:

```powershell
python -m pip install django==6.0.1
```

3. Migrar base de datos:

```powershell
python manage.py migrate
```

4. Ejecutar servidor:

```powershell
python manage.py runserver
```

5. Abrir:

- http://127.0.0.1:8000/

## Rutas principales

- `/` inicio
- `/productos/`
- `/productos/nuevo/`
- `/proveedores/`
- `/proveedores/nuevo/`
- `/pedidos/`
- `/pedidos/nuevo/`
- `/estadisticas/`
- `/login/`
- `/signup/`
- `/admin/`

## Roles y permisos

- Hay vistas que piden login.
- Estadisticas y algunas acciones de gestion piden rol de empleado.
- Empleado = usuario `is_staff` o en grupo `EMPLEADO` (y en pedidos tambien `GERENTE`).

## Tests

```powershell
python manage.py test
```

Estado actual: **64 tests OK**.

## Credenciales local (si existen)

- Usuario: `admin`
- Password: `1234`

## Trabajo futuro

- Mejorar el diseno de todas las plantillas para que tengan un estilo comun.
- Anadir exportacion de pedidos a PDF o CSV.
- Anadir filtros mas avanzados por fechas y cliente.
