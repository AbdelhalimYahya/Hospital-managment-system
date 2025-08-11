from abc import ABC, abstractmethod
from datetime import datetime

# Abstract Class - Employee (Abstraction, Liskov Substitution Principle)
class Employee(ABC):
    def __init__(self, emp_id, name, role):
        self._emp_id = emp_id  # Encapsulation (Private attribute)
        self._name = name
        self._role = role
    
    @abstractmethod
    def get_details(self):
        pass  # Abstraction - forces subclasses to implement this method

    def get_id(self):  # Encapsulation - getter method
        return self._emp_id
    
    def get_name(self):
        return self._name
    
# Doctor Class (Inheritance, Open-Closed Principle)
class Doctor(Employee):
    def __init__(self, emp_id, name, specialization):
        super().__init__(emp_id, name, "Doctor")
        self._specialization = specialization
    
    def prescribe(self, patient, prescription_details):
        prescription = PrescriptionFactory.create_prescription(self, patient, prescription_details)  # Factory Pattern
        HospitalDatabase.add_prescription(prescription)
        return prescription
    
    def get_details(self):
        return f"Doctor {self._name}, Specialization: {self._specialization}"

# Data Entry Class (Single Responsibility Principle - Handles records only)
class DataEntry(Employee):
    def __init__(self, emp_id, name):
        super().__init__(emp_id, name, "Data Entry")
    
    def search_record(self, table_name, record_id):  # Encapsulation - controlled access to records
        return HospitalDatabase.search_record(table_name, record_id)
    
    def add_record(self, table_name, data):
        return HospitalDatabase.add_record(table_name, data)
    
    def delete_record(self, table_name, record_id):
        return HospitalDatabase.delete_record(table_name, record_id)
    
    def print_prescription(self, prescription_id):
        prescription = HospitalDatabase.get_prescription(prescription_id)
        return f"Printing Prescription ID {prescription_id}: {prescription.details}"
    
    def get_details(self):
        return f"Data Entry {self._name}"

# Manager Class (Inheritance)
class Manager(Employee):
    def __init__(self, emp_id, name):
        super().__init__(emp_id, name, "Manager")
    
    def get_details(self):
        return f"Manager {self._name}"

# Patient Class (Encapsulation - Private attributes, Composition - Holds prescriptions)
class Patient:
    def __init__(self, patient_id, name, age):
        self._patient_id = patient_id
        self._name = name
        self._age = age
        self._prescriptions = []  # Composition - patient "has" prescriptions
    
    def add_prescription(self, prescription):
        self._prescriptions.append(prescription)
    
    def get_details(self):
        return f"Patient {self._name}, Age: {self._age}"

# Prescription Class with Factory Pattern (Encapsulation, Single Responsibility, Factory Pattern)
class Prescription:
    def __init__(self, doctor, patient, details):
        self._prescription_id = f"RX{int(datetime.now().timestamp())}"  # Encapsulation - unique prescription ID
        self._doctor = doctor
        self._patient = patient
        self._details = details
        self._timestamp = datetime.now()
    
    @property
    def details(self):
        return f"{self._details} (Prescribed by {self._doctor.get_name()} on {self._timestamp})"
    
    def get_id(self):
        return self._prescription_id

class PrescriptionFactory:  # Factory Pattern - Creates prescription objects
    @staticmethod
    def create_prescription(doctor, patient, details):
        prescription = Prescription(doctor, patient, details)
        patient.add_prescription(prescription)
        return prescription

# Database Simulation (Single Responsibility, Encapsulation)
class HospitalDatabase:
    employees = {}  # Encapsulation - Stores employee records
    patients = {}  # Encapsulation - Stores patient records
    prescriptions = {}  # Encapsulation - Stores prescription records
    
    @classmethod
    def add_record(cls, table_name, data):  # Encapsulation - manages records internally
        table = getattr(cls, table_name, None)
        if table is not None:
            table[data.get_id()] = data
            return f"Record added to {table_name}: {data.get_id()}"
        return "Invalid table name"
    
    @classmethod
    def search_record(cls, table_name, record_id):
        table = getattr(cls, table_name, None)
        return table.get(record_id, "Record not found") if table else "Invalid table name"
    
    @classmethod
    def delete_record(cls, table_name, record_id):
        table = getattr(cls, table_name, None)
        if table and record_id in table:
            del table[record_id]
            return f"Record {record_id} deleted from {table_name}"
        return "Record not found or invalid table"
    
    @classmethod
    def add_prescription(cls, prescription):
        cls.prescriptions[prescription.get_id()] = prescription
    
    @classmethod
    def get_prescription(cls, prescription_id):
        return cls.prescriptions.get(prescription_id, "Prescription not found")

# Example Usage (Dependency Injection - Doctor prescribing to patient)
doctor = Doctor(101, "Dr. Smith", "Cardiology")
patient = Patient(201, "John Doe", 45)
data_entry = DataEntry(301, "Alice")
prescription = doctor.prescribe(patient, "Take 2 pills daily")
print(data_entry.print_prescription(prescription.get_id()))