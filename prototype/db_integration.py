import pymysql
import mysql.connector
from mysql.connector import Error
from abc import ABC, abstractmethod
from datetime import datetime
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Hello, Docker!"



# Abstract Class - Employee (Abstraction, Liskov Substitution Principle)
class Employee(ABC):
    def __init__(self, emp_id, name, role):
        self._emp_id = emp_id
        self._name = name
        self._role = role
    
    @abstractmethod
    def get_details(self):
        pass  # Abstraction - forces subclasses to implement this method

    def get_id(self): 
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

# Data Entry Class (Single Responsibility )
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
    def __init__(self, patient_id, name, age, disease):
        self._patient_id = patient_id
        self._name = name
        self._age = age
        self._disease = disease
        self._prescriptions = []  # Composition
    
    def add_prescription(self, prescription):
        self._prescriptions.append(prescription)
    
    def get_details(self):
        return f"Patient {self._name}, Age: {self._age}, Disease : {self._disease}"

# Prescription Class with Factory Pattern (Encapsulation, Single Responsibility, Factory Pattern)
class Prescription:
    def __init__(self, doctor, patient, details):
        self._prescription_id = f"RX{int(datetime.now().timestamp())}"
        self._doctor = doctor
        self._patient = patient
        self._details = details
        self._timestamp = datetime.now()
    
    def details(self):
        return f"{self._details} (Prescribed by {self._doctor.get_name()} on {self._timestamp})"
    
    def get_id(self):
        return self._prescription_id

class PrescriptionFactory:  # Factory Pattern
    @staticmethod
    def create_prescription(doctor, patient, details):
        prescription = Prescription(doctor, patient, details)
        patient.add_prescription(prescription)
        return prescription

# Database Management Class
class HospitalDatabase:
    @staticmethod
    def get_connection():
        """إنشاء اتصال بقاعدة البيانات"""
        connection=pymysql.connect(
            host="localhost",
            user="root",
            password="1234",
            database="hospital_db"
        )
        return connection

    @classmethod
    def add_employee(cls, employee):
        connection=cls.get_connection()
        cursor=connection.cursor()
        try:
            cursor.execute("INSERT INTO employees ( name, role) VALUES (%s, %s)",(employee.get_name(),employee._role))
            emp_id=cursor.lastrowid
            if employee._role == "Doctor":
                query = "INSERT INTO doctors (emp_id, specialization) VALUES (%s, %s)"
                values = (emp_id, employee._specialization)
            elif employee._role == "Data Entry":
                query = "INSERT INTO data_entries (emp_id) VALUES (%s)"
                values = (emp_id,)
            elif employee._role == "Manager":
                query = "INSERT INTO managers (emp_id) VALUES (%s)"
                values = (emp_id,)
            else:
              return "Invalid role"
        
            cursor.execute(query,values)
            connection.commit()
            message= f"Employee {employee.get_name()} added successfully!"
            print (message)
            return(message)
        except Error as err:
           return f"Error: {err}"
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def add_patient(cls, patient):
        """إضافة مريض جديد"""
        connection = cls.get_connection()
        cursor = connection.cursor()
        try:
            query = "INSERT INTO patients (name, age, disease) VALUES (%s, %s, %s)"
            cursor.execute("INSERT INTO patients (name, age, disease) VALUES (%s, %s, %s)",(patient._name, patient._age, patient._disease))
            connection.commit()
            return f"Patient {patient._name} added successfully!"
        except Error as err:
            return f"Error: {err}"
        finally:
            cursor.close()
            connection.close()


    @classmethod
    def add_prescription(cls, prescription):
        """إضافة وصفة طبية"""
        connection = cls.get_connection()
        cursor = connection.cursor()
        try:
            query = """
                INSERT INTO prescriptions (id, doctor_id, patient_id, details) 
                VALUES (%s, 
                    (SELECT doctor_id FROM doctors WHERE emp_id = %s), 
                    (SELECT patient_id FROM patients WHERE name = %s), 
                    %s
                )
            """
            values = (
                prescription.get_id(),
                prescription._doctor.get_id(),
                prescription._patient._name, 
                prescription._details
            )
            cursor.execute(query, values)
            connection.commit()
            return "Prescription added successfully!"
        except mysql.connector.Error as err:
            return f"Error: {err}"
        finally:
            cursor.close()
            connection.close()
    


    @classmethod
    def search_record(cls, table_name, record_id):
        """ البحث عن سجل في أي جدول باستخدام `id` """
        connection = cls.get_connection()
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        try:
            # التحقق من صحة اسم الجدول لمنع SQL Injection
            valid_tables = {"employees", "patients", "doctors", "data_entries", "managers", "prescriptions"}
            if table_name not in valid_tables:
                return None
            
            query = f"SELECT * FROM {table_name} WHERE {table_name[:-1]}_id = %s"
            cursor.execute(query, (record_id,))
            result = cursor.fetchone()
            if result :
                return result
            else :
                print (f"This ID Not Found in {table_name}")
                return None 
        except mysql.connector.Error as err:
            return None
        finally:
            cursor.close()
            connection.close()
 
    
    @classmethod
    def delete_record(cls, table_name, record_id):
        connection = cls.get_connection()
        cursor = connection.cursor()
        try:
            valid_tables = {"employees", "patients", "doctors", "data_entries", "managers", "prescriptions"}
            if table_name not in valid_tables:
                return "Invalid table name"
            query = f"SELECT * FROM {table_name} WHERE {table_name[:-1]}_id = %s"
            cursor.execute(query, (record_id,))
            connection.commit()
            if cursor.rowcount > 0:
                return f"Record {record_id} deleted successfully from {table_name}."
            else:
                return f"No record found with ID {record_id} in {table_name}."
        except mysql.connector.Error as err:
            return f"Error: {err}"
        finally:
            cursor.close()
            connection.close()
    
    @classmethod
    def get_prescription(cls, prescription_id):
        connection = cls.get_connection()
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM prescriptions WHERE id = %s", (prescription_id,))
            result = cursor.fetchone()
        
            if result:
                return result
            else:
                return f"Not Found By This ID : {prescription_id}"
    
        except pymysql.Error as err:
            return f"Error: {err}"
    
        finally:
         cursor.close()
         connection.close()

# User Input for Interactive Usage
def main():
    while True:
        try:
            print("\nHospital Management System")
            print("1. Add Doctor")
            print("2. Add Data Entry")
            print("3. Add Manager")
            print("4. Add Patient")
            print("5. Prescribe Medicine")
            print("6. Print Prescription")
            print("7. Exit")

            choice = input("Enter your choice: ")

            if choice == "1":
                emp_id = input("Enter Doctor ID: ")
                name = input("Enter Doctor Name: ")
                specialization = input("Enter Specialization: ")
                doctor = Doctor(emp_id, name, specialization)
                print(HospitalDatabase.add_employee(doctor))

            elif choice == "2":
                emp_id = input("Enter Data Entry ID: ")
                name = input("Enter Data Entry Name: ")
                data_entry = DataEntry(emp_id, name)
                print(HospitalDatabase.add_employee(data_entry))

            elif choice == "3":
                emp_id = input("Enter Manager ID: ")
                name = input("Enter Manager Name: ")
                manager = Manager(emp_id, name)
                print(HospitalDatabase.add_employee(manager))

            elif choice == "4":
                patient_id = input("Enter Patient ID: ")
                name = input("Enter Patient Name: ")
                age = int(input("Enter Patient Age: "))  # Convert age to int
                disease = input("Enter Patient Disease: ")
                patient = Patient(patient_id, name, age, disease)
                print(HospitalDatabase.add_patient(patient))

            elif choice == "5":
                doctor_id = input("Enter Doctor ID: ")
                patient_id = input("Enter Patient ID: ")
                details = input("Enter Prescription Details: ")
                
                doctor_data = HospitalDatabase.search_record("doctors", doctor_id)
                patient_data = HospitalDatabase.search_record("patients", patient_id)

                if doctor_data is None:
                    print("Error: Doctor not found.")
                    continue

                if patient_data is None:
                    print("Error: Patient not found.")
                    continue

                doctor = Doctor(doctor_data["emp_id"], doctor_data["name"], doctor_data["specialization"])
                patient = Patient(patient_data["patient_id"], patient_data["name"], patient_data["age"], patient_data["disease"])
                
                prescription = doctor.prescribe(patient, details)
                HospitalDatabase.add_prescription(prescription)
                print(f"Prescription Created: {prescription.get_id()}")



            elif choice == "6":
                prescription_id = input("Enter Prescription ID: ")
                print(HospitalDatabase.get_prescription(prescription_id))

            elif choice == "7":
                break

            else:
                print("Invalid choice! Please select a valid option.")

        except Exception as e:
            print(f"An error occurred: {e}")
if __name__ == "__main__":
    main()
    app.run(debug=True, port=3306)