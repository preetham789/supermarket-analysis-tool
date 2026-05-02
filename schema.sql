CREATE DATABASE IF NOT EXISTS supermarket_analysis;

USE supermarket_analysis;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_id VARCHAR(20) NOT NULL,
    sale_date DATE NOT NULL,
    sale_time TIME NOT NULL,
    item VARCHAR(80) NOT NULL,
    category VARCHAR(80) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    city VARCHAR(50) NOT NULL,
    revenue DECIMAL(10,2) NOT NULL
);
