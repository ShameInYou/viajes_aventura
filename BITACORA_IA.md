# Auditoría de Uso Crítico de Inteligencia Artificial
**Proyecto:** Sistema de Gestión Segura para Agencia de Viajes "Viajes Aventura" (TI3021 - ES4)  
**Equipo:** Gabriel Gaspar Jara Ávila, Juan Márquez Carabante, Ignacio Rojas Noches  
**Herramientas IA:** Gemini / Antigravity (Google) en Visual Studio Code  
**Fecha de Cierre:** 13 de diciembre de 2026  

---

## 1. Protocolo de Supervisión Técnica
Durante el desarrollo del sistema **Viajes Aventura**, el equipo utilizó asistentes de inteligencia artificial generativa como apoyo para acelerar la codificación repetitiva, docstrings y baterías de prueba. Bajo un protocolo estricto de revisión humana, ningún código sugerido fue integrado a la rama `main` sin ser auditado contra:
1. El esquema relacional en **MySQL 8.0** (`database/schema.sql`).
2. Las multiplicidades y firmas del **Diagrama de Clases UML**.
3. Los controles de seguridad **OWASP Top 10** (`A01` Control de Acceso, `A02` Criptografía con `bcrypt` y `A03` Prevención de Inyección SQL mediante `%s`).

---

## 2. Registro de Interacciones, Prompts y Correcciones Aplicadas

### Fase 1: Arquitectura y Contrato de Base de Datos (`schema.sql`, `conexion.py`)
* **Prompt utilizado:**  
  > *"Analiza los requerimientos (ES4 - Viajes Aventura), contrasta los RF/RNF con el tablero Trello y revisa el contrato exacto de tablas en schema.sql antes de implementar la capa de persistencia."*
* **Auditoría y corrección aplicada:**
  * La IA asumió inicialmente `mysql-connector-python` con cursores por tupla y un margen comercial en monto fijo. Al auditar `schema.sql` y `conexion.py`, se estandarizaron todos los DAO sobre **PyMySQL** con `DictCursor` (acceso por clave `fila["id"]` y gestión segura con `with`) y se definió `margen_agencia` (`DECIMAL(5,2)`) como porcentaje (`%`) para evitar desbordamientos numéricos en MySQL.

### Fase 2: Seguridad Criptográfica y Validación de Entradas (`seguridad.py`, `validador.py`)
* **Prompt utilizado:**  
  > *"Implementa la clase Seguridad en Python para cifrar y verificar contraseñas con bcrypt sin almacenar texto plano (RNF-01) y Validador para sanitizar correos, textos, montos y rangos de fechas (RF-13)."*
* **Auditoría y corrección aplicada:**
  * La sugerencia inicial retornaba `bytes` crudos desde `bcrypt.hashpw()`, generando incompatibilidades con columnas `VARCHAR(255)`. Se decodificó explícitamente a `.decode('utf-8')` fijando `bcrypt.gensalt(rounds=12)`.
  * En `Validador`, se agregaron validaciones para rechazar cadenas compuestas solo por espacios (`strip()`) y fechas de término anteriores a las de inicio.

### Fase 3: Gestión Segura de Destinos (`destino.py`, `destino_dao.py`)
* **Prompt utilizado:**  
  > *"Implementa Destino.desactivar() y los 5 métodos de DestinoDAO aplicando baja lógica sin romper integridad referencial (RF-03), consultas parametrizadas %s (RNF-02) y captura de errores."*
* **Auditoría y corrección aplicada:**
  * Se agregó una guardia en `Destino.desactivar()` para lanzar `ValueError` si el destino ya estaba inactivo.
  * Se creó el método auxiliar `_validar_id()` para rechazar identificadores no enteros, booleanos (`isinstance(x, bool)`) o negativos antes de consultar la base de datos.
  * Se auditó el 100% de las consultas verificando marcadores `%s` y se capturó `pymysql.IntegrityError` ejecutando `rollback()` y traduciendo duplicados a un `ValueError` controlado.

### Fase 4: Paquetes Turísticos y Reservas Transaccionales (`paquete_dao.py`, `reserva_dao.py`)
* **Prompt utilizado:**  
  > *"Implementa calcular_costo() evitando errores de redondeo (RF-06) y las transacciones atómicas en PaqueteTuristicoDAO.crear() y ReservaDAO.crear_reserva_transaccional() (RF-08, RF-09)."*
* **Auditoría y corrección aplicada:**
  * Se descartó la aritmética `float` sugerida y se implementó `calcular_costo()` con `Decimal` y redondeo `ROUND_HALF_UP` a 2 decimales.
  * Se eliminó un `f-string` en una cláusula de estado reemplazándolo por parámetros `%s` (cumplimiento estricto de RNF-02).
  * Al inspeccionar `PyMySQL` bajo `autocommit=True`, se invocó `conexion.begin()` explícitamente en `PaqueteTuristicoDAO.crear()` y `ReservaDAO.crear_reserva_transaccional()`, incorporando bloqueo pesimista (`SELECT ... FOR UPDATE`) y `rollback()` explícito ante fallos para impedir sobreventa e inconsistencias.

### Fase 5: Manejo de Excepciones, Logging y Pruebas Automatizadas (`main.py`)
* **Prompt utilizado:**  
  > *"Configura captura global de excepciones en main.py sin exponer trazas SQL en consola (RNF-06) y ejecuta pruebas unitarias con unittest validando casos límite, rollback transaccional y ausencia de f-strings SQL."*
* **Auditoría y corrección aplicada:**
  * Se descartó imprimir `traceback.print_exc()` en consola por riesgo de exposición de rutas internas y estructura de tablas, configurando `logging` hacia `logs/sistema.log`.
  * Se ejecutó una batería de pruebas automatizadas (`8/8 OK` en `0.017s`) cubriendo baja lógica, cálculos con margen porcentual, `rollback()` ante fallos simulados y auditoría estática por expresiones regulares confirmando cero `f-strings` SQL en los archivos DAO.

---

## 3. Conclusión
La asistencia de IA optimizó los tiempos de codificación repetitiva y generación de pruebas, mientras que la revisión técnica manual garantizó la integridad transaccional ACID, la precisión aritmética y el cumplimiento de los controles de seguridad exigidos antes de consolidar la entrega en `main`.[cite: 2]