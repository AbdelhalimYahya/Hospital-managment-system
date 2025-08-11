-- Create the database
CREATE DATABASE IF NOT EXISTS hospital_db;
USE hospital_db;

-- Employees Table (Includes Doctors, DataEntry, and Managers)
CREATE TABLE IF NOT EXISTS employees (
    id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL
);

-- Patients Table
CREATE TABLE IF NOT EXISTS patients (
    id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL
);

-- Prescriptions Table
CREATE TABLE IF NOT EXISTS prescriptions (
    id VARCHAR(50) PRIMARY KEY,
    doctor VARCHAR(100) NOT NULL,
    patient VARCHAR(100) NOT NULL,
    details TEXT NOT NULL,
    timestamp DATETIME NOT NULL,
    FOREIGN KEY (doctor) REFERENCES employees(name) ON DELETE CASCADE,
    FOREIGN KEY (patient) REFERENCES patients(name) ON DELETE CASCADE
);
