import pymysql
from abc import ABC, abstractmethod
from datetime import datetime

# Database Connection
connection = pymysql.connect(
    host='localhost',
    user='root',
    password='password',
    database='hospital_db'
)
cursor = connection.cursor()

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

# Database Management Class
class HospitalDatabase:
    @classmethod
    def add_record(cls, table_name, data):
        if table_name == "employees":
            cursor.execute("INSERT INTO employees (id, name, role) VALUES (%s, %s, %s)", (data.get_id(), data.get_name(), data._role))
        elif table_name == "patients":
            cursor.execute("INSERT INTO patients (id, name, age) VALUES (%s, %s, %s)", (data._patient_id, data._name, data._age))
        connection.commit()
        return f"Record added to {table_name}: {data.get_id()}"
    
    @classmethod
    def search_record(cls, table_name, record_id):
        cursor.execute(f"SELECT * FROM {table_name} WHERE id = %s", (record_id,))
        result = cursor.fetchone()
        if result:
            if table_name == "employees":
                return Doctor(result[0], result[1], "General")  # Assuming a default specialization
            elif table_name == "patients":
                return Patient(result[0], result[1], result[2])
        return None
    
    @classmethod
    def delete_record(cls, table_name, record_id):
        cursor.execute(f"DELETE FROM {table_name} WHERE id = %s", (record_id,))
        connection.commit()
        return f"Record {record_id} deleted from {table_name}"
    
    @classmethod
    def add_prescription(cls, prescription):
        cursor.execute("INSERT INTO prescriptions (id, doctor, patient, details, timestamp) VALUES (%s, %s, %s, %s, %s)",
                       (prescription.get_id(), prescription._doctor.get_name(), prescription._patient._name, prescription._details, prescription._timestamp))
        connection.commit()
    
    @classmethod
    def get_prescription(cls, prescription_id):
        cursor.execute("SELECT * FROM prescriptions WHERE id = %s", (prescription_id,))
        return cursor.fetchone()

# User Input for Interactive Usage
def main():
    while True:
        print("\nHospital Management System")
        print("1. Add Doctor")
        print("2. Add Patient")
        print("3. Prescribe Medicine")
        print("4. Print Prescription")
        print("5. Exit")
        
        choice = input("Enter your choice: ")
        
        if choice == "1":
            emp_id = input("Enter Doctor ID: ")
            name = input("Enter Doctor Name: ")
            specialization = input("Enter Specialization: ")
            doctor = Doctor(emp_id, name, specialization)
            HospitalDatabase.add_record("employees", doctor)
        
        elif choice == "2":
            patient_id = input("Enter Patient ID: ")
            name = input("Enter Patient Name: ")
            age = input("Enter Patient Age: ")
            patient = Patient(patient_id, name, age)
            HospitalDatabase.add_record("patients", patient)
        
        elif choice == "3":
            doctor_id = input("Enter Doctor ID: ")
            patient_id = input("Enter Patient ID: ")
            details = input("Enter Prescription Details: ")
            doctor = HospitalDatabase.search_record("employees", doctor_id)
            patient = HospitalDatabase.search_record("patients", patient_id)
            if doctor and patient:
                prescription = doctor.prescribe(patient, details)
                print(f"Prescription Created: {prescription.get_id()}")
            else:
                print("Invalid Doctor or Patient ID")
        
        elif choice == "4":
            prescription_id = input("Enter Prescription ID: ")
            print(HospitalDatabase.get_prescription(prescription_id))
        
        elif choice == "5":
            break

if __name__ == "__main__":
    main()