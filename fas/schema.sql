CREATE DATABASE IF NOT EXISTS agencia_viaje_db;
USE agencia_viaje_db;

-- 1. Tabla Personas (Clase base)
CREATE TABLE IF NOT EXISTS personas (
    rut VARCHAR(20) PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) NOT NULL,
    telefono VARCHAR(20)
);

-- 2. Tabla Usuarios (Hereda de Persona / Credenciales y acceso)
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    rut VARCHAR(20) NOT NULL UNIQUE,
    nombre_usuario VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(50) NOT NULL,
    FOREIGN KEY (rut) REFERENCES personas(rut) ON DELETE CASCADE
);

-- 3. Tabla Destinos
CREATE TABLE IF NOT EXISTS destinos (
    id_destino INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    ciudad_pais VARCHAR(100) NOT NULL,
    precio_base DOUBLE NOT NULL,
    cupos_disponibles INT NOT NULL
);

-- 4. Tabla Paquetes Turísticos
CREATE TABLE IF NOT EXISTS paquetes_turisticos (
    id_paquete INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    descuento DOUBLE NOT NULL DEFAULT 0.0
);

-- 5. Tabla Intermedia Paquete - Destino (Relación N:M / Agregación)
CREATE TABLE IF NOT EXISTS paquete_destino (
    id_paquete INT NOT NULL,
    id_destino INT NOT NULL,
    PRIMARY KEY (id_paquete, id_destino),
    FOREIGN KEY (id_paquete) REFERENCES paquetes_turisticos(id_paquete) ON DELETE CASCADE,
    FOREIGN KEY (id_destino) REFERENCES destinos(id_destino) ON DELETE CASCADE
);

-- 6. Tabla Reservas
CREATE TABLE IF NOT EXISTS reservas (
    id_reserva INT AUTO_INCREMENT PRIMARY KEY,
    fecha_reserva DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cantidad_personas INT NOT NULL,
    monto_total DOUBLE NOT NULL,
    estado VARCHAR(50) NOT NULL DEFAULT 'PENDIENTE',
    rut_persona VARCHAR(20) NOT NULL,
    id_paquete INT NOT NULL,
    FOREIGN KEY (rut_persona) REFERENCES personas(rut) ON DELETE CASCADE,
    FOREIGN KEY (id_paquete) REFERENCES paquetes_turisticos(id_paquete) ON DELETE CASCADE
);