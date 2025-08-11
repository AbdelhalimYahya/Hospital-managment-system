import pytest , pymysql
from db_integration import Doctor, Patient, DataEntry, Manager,  HospitalDatabase

@pytest.fixture
def setup_data():
    doctor = Doctor(1, "Dr. Ahmed", "Heart Doctor")
    patient = Patient(200, "Mohamed Ahmed", 45 ,'Heart Disease')
    data_entry = DataEntry(450, "Khaled Rami")
    manager = Manager(600, "Mr. Mohamed Ziad")

    HospitalDatabase.patients = {}
    HospitalDatabase.prescriptions = {}
    HospitalDatabase.employees = {}

    return doctor, patient, data_entry, manager

def test_manager_creation(setup_data):
    _, _, _, manager = setup_data
    assert manager.get_name() == "Mr. Mohamed Ziad"
    assert manager.get_details() == "Manager Mr. Mohamed Ziad"

def test_doctor_creation(setup_data):
    doctor, _, _, _ = setup_data
    assert doctor.get_name() == "Dr. Ahmed"
    assert doctor.get_details() == "Doctor Dr. Ahmed, Specialization: Heart Doctor"

def test_patient_creation(setup_data):
    _, patient, _, _ = setup_data
    assert patient.get_details() == "Patient Mohamed Ahmed, Age: 45, Disease : Heart Disease"


def test_data_entry_creation(setup_data):
    _, _, data_entry, _ = setup_data
    assert data_entry.get_details() == "Data Entry Khaled Rami"
@pytest.fixture
def return_connection():
    connection = pymysql.connect(
        host="localhost",
        user="root",
        password="1234",
        database="hospital_db"
    )
    yield connection  
    connection.close() 

def test_connection(return_connection):
    connection = return_connection

    assert connection is not None 
    print("Database connection successful!")

def test_add_patient(return_connection):
    cursor = return_connection.cursor()
    query = "INSERT INTO patients (name, age, disease) VALUES (%s, %s, %s)"
    values = ("Khaled", 30, "Flu")
    cursor.execute(query, values)
    return_connection.commit()
    cursor.execute("SELECT name, age, disease FROM patients WHERE name = 'Khaled'")
    result = cursor.fetchone()
    assert result == ("Khaled", 30, "Flu")
    print("Patient Added Sucessfull !!")
    cursor.execute("DELETE FROM patients WHERE name = 'Khaled'")
    return_connection.commit()


def test_get_patient(return_connection):
    cursor = return_connection.cursor()

    cursor.execute("INSERT INTO patients (name, age, disease) VALUES ('Ziad', 40, 'Cold')")
    return_connection.commit()

    cursor.execute("SELECT name, age, disease FROM patients WHERE name = 'Ziad'")
    result = cursor.fetchone()
    assert result == ('Ziad', 40, 'Cold')
    print(" Patient retrieved successfully!")
    cursor.execute("DELETE FROM patients WHERE name = 'Ziad'")
    return_connection.commit()

def test_delete_patient(return_connection):
    cursor = return_connection.cursor()
    query = "DELETE FROM patients WHERE name = %s"
    cursor.execute(query, ("Ahmed",))
    return_connection.commit()
    
    cursor.execute("SELECT name FROM patients WHERE name = 'Ahmed'")
    result = cursor.fetchone()
    
    assert result == None  
    print(" Patient deletion successful!")





