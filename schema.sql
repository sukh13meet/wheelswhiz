CREATE DATABASE IF NOT EXISTS wheelswhiz;
USE wheelswhiz;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vehicles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    type ENUM('car', 'bike') NOT NULL,
    price_per_day DECIMAL(10,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    booking_type ENUM('booking', 'rental') NOT NULL DEFAULT 'booking',
    status ENUM('pending', 'confirmed', 'completed', 'cancelled') NOT NULL DEFAULT 'pending',
    start_datetime DATETIME NOT NULL,
    end_datetime DATETIME NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE
);

CREATE INDEX idx_bookings_vehicle_start ON bookings(vehicle_id, start_datetime);

-- Sample vehicles (matches gallery names in templates/vehicles.html)
INSERT INTO vehicles (name, type, price_per_day) VALUES
('Honda City', 'car', 2500.00),
('Hyundai Creta', 'car', 3000.00),
('Royal Enfield', 'bike', 1200.00),
('Yamaha R15', 'bike', 1000.00);

-- Admin: register once in the app, then run:
-- UPDATE users SET role = 'admin' WHERE email = 'your@email.com';
