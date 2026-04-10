Clinic Management System

Overview
This is a Python-based Clinic Management System that manages staff and patients. It allows adding nurses, doctors, and patients, recording visits, searching data, and generating daily reports. The system uses OOP, file storage, and a simple GUI dashboard

Features
1. Add Nurse and Doctor
2. Add Regular and VIP Patients
3. Search by name
4. Record patient visits
5. View staff and patient lists
6. Generate daily report (terminal + GUI)
7. Auto-save data using pickle


Run:
Choose options from the menu (1–11)

Data Storage
Data is saved in: clinic_data.pkl
Automatically loads when program starts

Key Design Decisions
1. OOP Design: Classes like MedicalStaff, Patient, ClinicManager improve structure
2. Inheritance: Reduces duplication (e.g., Nurse & Doctor)
3. Central Management: All logic handled in ClinicManager
4. Data Persistence: Uses pickle for saving/loading data
5. Input Validation: Prevents invalid inputs
6. Dual Interface: Terminal menu + Tkinter dashboard

Limitations
1. Local file storage only (no database)
2. GUI only for reports
3. No edit/delete features