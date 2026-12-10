-- =============================================================================
-- Base de Datos: Viajes Aventura (TI3021 - Programación Orientada a Objeto Seguro)
-- Motor: MySQL Server 8.0 (Normalizado en 3FN)
-- =============================================================================

CREATE DATABASE IF NOT EXISTS viajes_aventura
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE viajes_aventura;

-- -----------------------------------------------------------------------------
-- 1. Tabla: usuarios
-- Almacena administradores y clientes con hash bcrypt (nunca texto plano).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    rol ENUM('ADMIN', 'CLIENTE') NOT NULL DEFAULT 'CLIENTE',
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_usuarios_email UNIQUE (email)
) ENGINE=InnoDB;

-- -----------------------------------------------------------------------------
-- 2. Tabla: destinos
-- Catálogo de destinos turísticos con eliminación lógica (activo).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS destinos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    descripcion TEXT NOT NULL,
    ubicacion VARCHAR(150) NOT NULL,
    costo_base DECIMAL(10, 2) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_destinos_nombre UNIQUE (nombre),
    CONSTRAINT chk_destinos_costo_base CHECK (costo_base >= 0)
) ENGINE=InnoDB;

-- -----------------------------------------------------------------------------
-- 3. Tabla: paquetes_turisticos
-- Paquetes con fechas, cupos disponibles, margen y costo total calculado.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS paquetes_turisticos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    cupos_disponibles INT NOT NULL,
    margen_agencia DECIMAL(5, 2) NOT NULL DEFAULT 0.00,
    costo_total DECIMAL(10, 2) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_paquetes_nombre UNIQUE (nombre),
    CONSTRAINT chk_paquetes_fechas CHECK (fecha_fin >= fecha_inicio),
    CONSTRAINT chk_paquetes_cupos CHECK (cupos_disponibles >= 0),
    CONSTRAINT chk_paquetes_margen CHECK (margen_agencia >= 0),
    CONSTRAINT chk_paquetes_costo CHECK (costo_total >= 0)
) ENGINE=InnoDB;

-- -----------------------------------------------------------------------------
-- 4. Tabla: paquete_destinos
-- Relación N:M en 3FN entre paquetes turísticos y destinos.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS paquete_destinos (
    paquete_id INT NOT NULL,
    destino_id INT NOT NULL,
    orden_visita INT NOT NULL DEFAULT 1,
    PRIMARY KEY (paquete_id, destino_id),
    CONSTRAINT fk_paquete_destinos_paquete
        FOREIGN KEY (paquete_id) REFERENCES paquetes_turisticos(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_paquete_destinos_destino
        FOREIGN KEY (destino_id) REFERENCES destinos(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_paquete_destinos_orden CHECK (orden_visita > 0)
) ENGINE=InnoDB;

-- -----------------------------------------------------------------------------
-- 5. Tabla: reservas
-- Registro de reservas efectuadas por clientes sobre paquetes turísticos.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS reservas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    paquete_id INT NOT NULL,
    fecha_reserva DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cantidad_personas INT NOT NULL,
    monto_total DECIMAL(10, 2) NOT NULL,
    estado ENUM('CONFIRMADA', 'CANCELADA') NOT NULL DEFAULT 'CONFIRMADA',
    CONSTRAINT fk_reservas_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_reservas_paquete
        FOREIGN KEY (paquete_id) REFERENCES paquetes_turisticos(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_reservas_personas CHECK (cantidad_personas > 0),
    CONSTRAINT chk_reservas_monto CHECK (monto_total >= 0)
) ENGINE=InnoDB;

-- =============================================================================
-- Datos Semilla Iniciales (Seed Data)
-- =============================================================================

-- Usuario Administrador inicial
-- Email: admin@viajesaventura.cl | Contraseña de prueba: Admin1234!
INSERT INTO usuarios (nombre, email, password_hash, rol, activo)
VALUES (
    'Administrador General',
    'admin@viajesaventura.cl',
    '$2b$12$fmyu0eCc.vVv3BnijBF4ueE940gvfrTk5ih8RUbJU8DiqaUNZP.VC',
    'ADMIN',
    TRUE
)
ON DUPLICATE KEY UPDATE email = email;

-- Destinos turísticos iniciales (2 destinos semilla)
INSERT INTO destinos (nombre, descripcion, ubicacion, costo_base, activo)
VALUES
    (
        'Torres del Paine',
        'Circuito de trekking por glaciares, lagos turquesa y macizo granítico.',
        'Región de Magallanes, Chile',
        185000.00,
        TRUE
    ),
    (
        'San Pedro de Atacama',
        'Recorrido por el Valle de la Luna, géiseres del Tatio y salares altiplánicos.',
        'Región de Antofagasta, Chile',
        145000.00,
        TRUE
    )
ON DUPLICATE KEY UPDATE nombre = nombre;
