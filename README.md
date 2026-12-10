# Viajes Aventura (TI3021 - Programación Orientada a Objeto Seguro)

Sistema de gestión y reservas turísticas desarrollado en **Python 3.x** bajo arquitectura en capas (**POO estricta + DAO + MySQL 8.0**), con hashing de contraseñas mediante **bcrypt**, validación centralizada de entradas, consultas SQL parametrizadas (`%s`) y credenciales aisladas en `.env`.

---

## 1. Requisitos previos

- **Python 3.10+** (recomendado)
- **MySQL Server 8.0**
- **Git**

---

## 2. Guía rápida de instalación y ejecución

1. **Clonar el repositorio y entrar al proyecto:**
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd viajes_aventura
   ```

2. **Crear y activar un entorno virtual:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno (`.env`):**
   ```bash
   cp .env.example .env
   ```
   Edita `.env` con tus credenciales locales de MySQL (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`).

5. **Crear la base de datos y cargar datos semilla en MySQL 8.0:**
   ```bash
   mysql -u root -p < database/schema.sql
   ```
   > **Usuario administrador semilla:** `admin@viajesaventura.cl` / Contraseña de prueba: `Admin1234!`

6. **Ejecutar la aplicación:**
   ```bash
   python -m src.main
   ```

---

## 3. Estructura de carpetas y arquitectura

```text
viajes_aventura/
├── .env.example                 # Plantilla de variables de entorno (MySQL)
├── .gitignore                   # Exclusión de .env, venv/, __pycache__/ y .vscode/
├── requirements.txt             # Dependencias: mysql-connector-python, bcrypt, python-dotenv
├── README.md                    # Documentación, mapeo Trello y flujo Git
├── database/
│   └── schema.sql               # Script DDL en 3FN (5 tablas + datos semilla)
└── src/
    ├── __init__.py
    ├── main.py                  # Punto de entrada con manejo global de excepciones
    ├── config/
    │   ├── __init__.py
    │   └── conexion.py          # ConexionBD (Singleton con python-dotenv)
    ├── security/
    │   ├── __init__.py
    │   ├── seguridad.py         # Seguridad (generar_hash / verificar_password con bcrypt)
    │   └── validador.py         # Validador (email, texto, montos, rango de fechas)
    ├── models/                  # Entidades puras de dominio (sin SQL)
    │   ├── __init__.py
    │   ├── usuario.py           # Clase Usuario
    │   ├── destino.py           # Clase Destino
    │   ├── paquete_turistico.py # Clase PaqueteTuristico
    │   └── reserva.py           # Clase Reserva
    ├── dao/                     # Capa de persistencia (exclusiva SQL parametrizado %s)
    │   ├── __init__.py
    │   ├── usuario_dao.py       # Clase UsuarioDAO
    │   ├── destino_dao.py       # Clase DestinoDAO
    │   ├── paquete_dao.py       # Clase PaqueteTuristicoDAO
    │   └── reserva_dao.py       # Clase ReservaDAO
    └── views/                   # Interfaz de consola desacoplada de SQL
        ├── __init__.py
        ├── menu_principal.py    # Login, Registro y enrutamiento por rol
        ├── menu_admin.py        # Panel Administrador
        └── menu_cliente.py      # Panel Cliente
```

---

## 4. Mapeo con Tablero Trello y Distribución del Equipo (3 Integrantes)

La arquitectura está dividida por archivos exclusivos por módulo para que los 3 integrantes trabajen en paralelo con **cero conflictos de merge**.

| Carpeta / Archivo | Módulo / Responsabilidad | Tarjeta Trello Sugerida | Integrante / Rama Asignada |
| :--- | :--- | :--- | :--- |
| `database/schema.sql`<br>`src/config/conexion.py`<br>`src/main.py` | **Core / BD**<br>DDL 3FN, Singleton MySQL `.env`, arranque global | `[CORE-01] Base de datos 3FN y ConexionBD` | **Base compartida** (se aprueba en `dev` antes de bifurcar) |
| `src/security/seguridad.py`<br>`src/security/validador.py` | **Seguridad**<br>Hashing `bcrypt` y validaciones estrictas | `[SEG-01] Seguridad bcrypt y Validador de entradas` | **Integrante 1** (`feature/seguridad`) |
| `src/models/usuario.py`<br>`src/dao/usuario_dao.py` | **Seguridad / Auth**<br>Entidad `Usuario` y registro/login en MySQL | `[SEG-02] Modelo Usuario y UsuarioDAO (Auth)` | **Integrante 1** (`feature/seguridad`) |
| `src/models/destino.py`<br>`src/dao/destino_dao.py` | **Destinos**<br>Entidad `Destino` y CRUD con baja lógica | `[DES-01] Gestión de Destinos y DestinoDAO` | **Integrante 2** (`feature/destinos-paquetes`) |
| `src/models/paquete_turistico.py`<br>`src/dao/paquete_dao.py` | **Paquetes**<br>Cálculo de costos, cupos y transacción `paquete_destinos` | `[PAQ-01] PaqueteTuristico y PaqueteTuristicoDAO` | **Integrante 2** (`feature/destinos-paquetes`) |
| `src/models/reserva.py`<br>`src/dao/reserva_dao.py` | **Reservas**<br>Reserva transaccional con descuento atómico de cupos | `[RES-01] Reserva y ReservaDAO Transaccional` | **Integrante 3** (`feature/reservas-ui`) |
| `src/views/menu_principal.py`<br>`src/views/menu_admin.py`<br>`src/views/menu_cliente.py` | **UI Consola**<br>Menús desacoplados por rol (`ADMIN` / `CLIENTE`) | `[UI-01] Menús de consola desacoplados` | **Integrante 3** (`feature/reservas-ui`) |

---

## 5. Flujo de Ramas en Git (Trabajo sin Merge Conflicts)

El repositorio utiliza un flujo basado en **`main`**, **`dev`** y **ramas `feature/*`** por módulo:

```text
main (producción / entregas evaluadas)
 └── dev (integración continua del equipo)
      ├── feature/seguridad          -> Integrante 1 (security/, usuario.py, usuario_dao.py)
      ├── feature/destinos-paquetes  -> Integrante 2 (destino*, paquete*)
      └── feature/reservas-ui        -> Integrante 3 (reserva*, views/)
```

### Reglas de colaboración en Git:
1. **`main` está protegida:** Solo recibe Pull Requests (PR) desde `dev` cuando todas las pruebas funcionan correctamente.
2. **`dev` es la rama de integración:** Todo integrante crea su rama `feature/*` partiendo siempre desde `dev` actualizado:
   ```bash
   git checkout dev
   git pull origin dev
   git checkout -b feature/mi-modulo
   ```
3. **Propiedad estricta de archivos:** Cada integrante modifica únicamente los archivos asignados a su módulo en la tabla anterior (si necesita un ajuste en otro módulo, abre un comentario en el PR o coordina antes de editar).
4. **Integración mediante Pull Request:** Al finalizar una tarjeta Trello, sube tu rama y abre un PR hacia `dev` para revisión de código por al menos un compañero:
   ```bash
   git add .
   git commit -m "feat(modulo): descripción clara del cambio"
   git push -u origin feature/mi-modulo
   ```
5. **Prohibido subir secretos:** Verifica siempre con `git status` que `.env` nunca sea incluido en ningún commit.
