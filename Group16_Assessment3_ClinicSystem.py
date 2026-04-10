import os
import pickle       # Save and load data between program runs
import tkinter as tk
from tkinter import messagebox

# save all staff and patient data
DATA_FILE = "clinic_data.pkl"

#class
class MedicalStaff:
    #Base class for clinic staff

    def __init__(self, name, staff_id, hours_worked_today):
        self.name = name
        self.staff_id = staff_id
        self.hours_worked_today = hours_worked_today

    def work_more_hours(self, extra_hours):
        self.hours_worked_today += extra_hours

    def __str__(self):
        return (
            f"Name: {self.name}, Staff ID: {self.staff_id}, "
            f"Hours Worked Today: {self.hours_worked_today}"
        )


class Nurse(MedicalStaff):
    #Nurse subclass extending MedicalStaff

    def __init__(self, name, staff_id, hours_worked_today, patients_attended_today=0):
        super().__init__(name, staff_id, hours_worked_today)
        self.patients_attended_today = patients_attended_today

    def record_patient_attended(self):
        self.patients_attended_today += 1

    def __str__(self):
        return (
            f"Nurse -> {super().__str__()}, "
            f"Patients Attended Today: {self.patients_attended_today}"
        )


class Doctor(MedicalStaff):
    #Doctor subclass extending MedicalStaff.

    def __init__(self, name, staff_id, hours_worked_today, shift_budget, current_spending=0):
        super().__init__(name, staff_id, hours_worked_today)
        self.shift_budget = shift_budget
        self.current_spending = current_spending

    def add_expense(self, amount):
        self.current_spending += amount

    def is_within_budget(self, amount=0):
        return self.current_spending + amount <= self.shift_budget

    def budget_status(self):
        if self.current_spending <= self.shift_budget:
            return (
                f"Within budget (${self.current_spending:.2f} / "
                f"${self.shift_budget:.2f})"
            )
        return (
            f"Budget exceeded (${self.current_spending:.2f} / "
            f"${self.shift_budget:.2f})"
        )

    def __str__(self):
        return (
            f"Doctor -> {super().__str__()}, Shift Budget: ${self.shift_budget:.2f}, "
            f"Current Spending: ${self.current_spending:.2f}"
        )


class Patient:
    #Base class for patients.

    def __init__(self, name, contact_detail, number_of_visits=0):
        self.name = name
        self.contact_detail = contact_detail
        self.number_of_visits = number_of_visits

    def add_visit(self):
        self.number_of_visits += 1

    def calculate_priority(self):
        # Regular patients have standard priority.
        return 1

    def __str__(self):
        return (
            f"Patient -> Name: {self.name}, Contact: {self.contact_detail}, "
            f"Visits: {self.number_of_visits}, Priority: {self.calculate_priority()}"
        )


class VIPPatient(Patient):
    #VIP patient subclass extending Patient

    def __init__(self, name, contact_detail, number_of_visits=0, priority_care_tier="Gold"):
        super().__init__(name, contact_detail, number_of_visits)
        self.priority_care_tier = priority_care_tier

    def calculate_priority(self):
        # VIP patients receive higher priority than regular patients.
        tier_scores = {
            "Silver": 2,
            "Gold": 3,
            "Platinum": 4,
        }
        return tier_scores.get(self.priority_care_tier, 2)

    def __str__(self):
        return (
            f"VIP Patient -> Name: {self.name}, Contact: {self.contact_detail}, "
            f"Visits: {self.number_of_visits}, Tier: {self.priority_care_tier}, "
            f"Priority: {self.calculate_priority()}"
        )


class ClinicManager:
    #Container class that manages all staff and patients

    def __init__(self, clinic_name):
        self.clinic_name = clinic_name
        self.staff_members = []
        self.patients = []

    def add_staff_member(self, staff_member):
        if self.find_staff_by_name(staff_member.name) is not None:
            raise ValueError("A staff member with this name already exists.")
        self.staff_members.append(staff_member)
        self.save_data()

    def add_patient(self, patient):
        if self.find_patient_by_name(patient.name) is not None:
            raise ValueError("A patient with this name already exists.")
        self.patients.append(patient)
        self.save_data()

    def find_staff_by_name(self, name):
        for staff_member in self.staff_members:
            if staff_member.name.lower() == name.lower():
                return staff_member
        return None

    def find_patient_by_name(self, name):
        for patient in self.patients:
            if patient.name.lower() == name.lower():
                return patient
        return None

    def search_person_by_name(self, name):
        staff_member = self.find_staff_by_name(name)
        if staff_member is not None:
            return staff_member

        patient = self.find_patient_by_name(name)
        if patient is not None:
            return patient

        return None

    def list_all_staff(self):
        if not self.staff_members:
            return "No staff members in the system."
        return "\n".join(str(staff_member) for staff_member in self.staff_members)

    def list_all_patients(self):
        if not self.patients:
            return "No patients in the system."
        return "\n".join(str(patient) for patient in self.patients)

    def record_patient_for_nurse(self, nurse_name, patient_name):
        nurse = self.find_staff_by_name(nurse_name)
        patient = self.find_patient_by_name(patient_name)

        if nurse is None:
            raise ValueError("Nurse not found.")
        if not isinstance(nurse, Nurse):
            raise ValueError("The selected staff member is not a nurse.")
        if patient is None:
            raise ValueError("Patient not found.")

        nurse.record_patient_attended()
        patient.add_visit()
        self.save_data()

    def generate_daily_report(self):
        total_staff = len(self.staff_members)
        total_nurses = sum(isinstance(staff_member, Nurse) for staff_member in self.staff_members)
        total_doctors = sum(isinstance(staff_member, Doctor) for staff_member in self.staff_members)

        nurses = [staff_member for staff_member in self.staff_members if isinstance(staff_member, Nurse)]
        doctors = [staff_member for staff_member in self.staff_members if isinstance(staff_member, Doctor)]

        total_patients_attended = sum(nurse.patients_attended_today for nurse in nurses)

        if nurses:
            top_nurse = max(nurses, key=lambda nurse: nurse.patients_attended_today)
            if top_nurse.patients_attended_today > 0:
                top_nurse_name = top_nurse.name
            else:
                top_nurse_name = "No nurse has attended any patients yet"
        else:
            top_nurse_name = "No nurses available"

        if doctors:
            budget_status_list = [
                f"{doctor.name}: {doctor.budget_status()}" for doctor in doctors
            ]
            doctor_budget_status = " | ".join(budget_status_list)
        else:
            doctor_budget_status = "No doctors available"

        total_patients = len(self.patients)
        total_vip_patients = sum(isinstance(patient, VIPPatient) for patient in self.patients)

        return {
            "clinic_name": self.clinic_name,
            "total_staff": total_staff,
            "total_nurses": total_nurses,
            "total_doctors": total_doctors,
            "total_patients_attended": total_patients_attended,
            "top_nurse": top_nurse_name,
            "doctor_budget_status": doctor_budget_status,
            "total_patients": total_patients,
            "total_vip_patients": total_vip_patients,
        }

    def save_data(self):
        with open(DATA_FILE, "wb") as file:
            pickle.dump(self, file)

    @staticmethod
    def load_data(clinic_name="City Health Clinic"):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "rb") as file:
                    loaded_clinic = pickle.load(file)
                    return loaded_clinic
            except (pickle.PickleError, EOFError, OSError):
                print("Warning: Data file could not be loaded. Starting with a new system.")
        return ClinicManager(clinic_name)


class DailyReportDashboard:
    #Tkinter dashboard to display the daily report

    def __init__(self, clinic_manager):
        self.clinic_manager = clinic_manager
        self.window = tk.Tk()
        self.window.title("Daily Report Dashboard")
        self.window.geometry("700x420")
        self.window.configure(bg="#eaf6f6")

        header = tk.Label(
            self.window,
            text=f"Daily Report Dashboard - {self.clinic_manager.clinic_name}",
            font=("Arial", 18, "bold"),
            bg="#2a9dbb",
            fg="white",
            pady=12,
        )
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        self.labels = {}
        label_titles = [
            "Total Staff",
            "Nurses",
            "Doctors",
            "Patients Attended Today",
            "Top Nurse",
            "Doctor Budget Status",
            "Total Patients",
            "VIP Patients",
        ]

        row_number = 1
        for title in label_titles:
            title_label = tk.Label(
                self.window,
                text=title + ":",
                font=("Arial", 12, "bold"),
                bg="#eaf6f6",
                fg="#1f2a44",
                anchor="w",
            )
            title_label.grid(row=row_number, column=0, sticky="w", padx=20, pady=6)

            value_label = tk.Label(
                self.window,
                text="",
                font=("Arial", 12),
                bg="white",
                fg="#1f2a44",
                width=40,
                anchor="w",
                relief="solid",
                padx=8,
                pady=5,
                wraplength=350,
                justify="left",
            )
            value_label.grid(row=row_number, column=1, sticky="w", padx=10, pady=6)

            self.labels[title] = value_label
            row_number += 1

        refresh_button = tk.Button(
            self.window,
            text="Refresh Report",
            font=("Arial", 12, "bold"),
            bg="#4caf50",
            fg="white",
            padx=12,
            pady=8,
            command=self.refresh_report,
        )
        refresh_button.grid(row=row_number, column=0, columnspan=2, pady=20)

        self.refresh_report()
        def run(self):
            self.window.mainloop()

    def refresh_report(self):
        report = self.clinic_manager.generate_daily_report()
        
        # Update each label with the latest values
        self.labels["Total Staff"].config(text=str(report["total_staff"]))
        self.labels["Nurses"].config(text=str(report["total_nurses"]))
        self.labels["Doctors"].config(text=str(report["total_doctors"]))
        self.labels["Patients Attended Today"].config(text=str(report["total_patients_attended"]))
        self.labels["Top Nurse"].config(text=report["top_nurse"])
        self.labels["Doctor Budget Status"].config(text=report["doctor_budget_status"])
        self.labels["Total Patients"].config(text=str(report["total_patients"]))
        self.labels["VIP Patients"].config(text=str(report["total_vip_patients"]))

# VALIDATION FUNCTIONS

def get_non_empty_string(prompt):
    while True:
        value = input(prompt).strip()
        if value == "":
            print("Input cannot be empty. Please try again.")
        else:
            return value


def get_non_negative_float(prompt):
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("Value cannot be negative. Please try again.")
            else:
                return value
        except ValueError:
            print("Invalid input. Please enter a numeric value.")


def get_non_negative_int(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value < 0:
                print("Value cannot be negative. Please try again.")
            else:
                return value
        except ValueError:
            print("Invalid input. Please enter a whole number.")

# MENU ACTION FUNCTIONS

def add_nurse(clinic_manager):
    print("\n--- Add Nurse ---")
    name = get_non_empty_string("Enter nurse name: ")
    staff_id = get_non_empty_string("Enter nurse staff ID: ")
    hours_worked_today = get_non_negative_float("Enter hours worked today: ")

    try:
        nurse = Nurse(name, staff_id, hours_worked_today)
        clinic_manager.add_staff_member(nurse)
        print("Nurse added successfully.")
    except ValueError as error:
        print(error)


def add_doctor(clinic_manager):
    print("\n--- Add Doctor ---")
    name = get_non_empty_string("Enter doctor name: ")
    staff_id = get_non_empty_string("Enter doctor staff ID: ")
    hours_worked_today = get_non_negative_float("Enter hours worked today: ")
    shift_budget = get_non_negative_float("Enter shift budget: ")
    current_spending = get_non_negative_float("Enter current spending: ")

    try:
        doctor = Doctor(name, staff_id, hours_worked_today, shift_budget, current_spending)
        clinic_manager.add_staff_member(doctor)
        print("Doctor added successfully.")
    except ValueError as error:
        print(error)


def add_regular_patient(clinic_manager):
    print("\n--- Add Regular Patient ---")
    name = get_non_empty_string("Enter patient name: ")
    contact_detail = get_non_empty_string("Enter patient contact detail: ")
    number_of_visits = get_non_negative_int("Enter number of visits: ")

    try:
        patient = Patient(name, contact_detail, number_of_visits)
        clinic_manager.add_patient(patient)
        print("Regular patient added successfully.")
    except ValueError as error:
        print(error)


def add_vip_patient(clinic_manager):
    print("\n--- Add VIP Patient ---")
    name = get_non_empty_string("Enter VIP patient name: ")
    contact_detail = get_non_empty_string("Enter VIP patient contact detail: ")
    number_of_visits = get_non_negative_int("Enter number of visits: ")
    priority_care_tier = get_non_empty_string(
        "Enter priority care tier (Silver/Gold/Platinum): "
    )

    try:
        patient = VIPPatient(name, contact_detail, number_of_visits, priority_care_tier)
        clinic_manager.add_patient(patient)
        print("VIP patient added successfully.")
    except ValueError as error:
        print(error)


def search_person(clinic_manager):
    print("\n--- Search Person ---")
    name = get_non_empty_string("Enter the name to search: ")
    result = clinic_manager.search_person_by_name(name)

    if result is None:
        print("No staff member or patient found with that name.")
    else:
        print("Found:")
        print(result)


def record_patient_for_nurse(clinic_manager):
    print("\n--- Record Patient Attended by Nurse ---")
    nurse_name = get_non_empty_string("Enter nurse name: ")
    patient_name = get_non_empty_string("Enter patient name: ")

    try:
        clinic_manager.record_patient_for_nurse(nurse_name, patient_name)
        print("Patient attendance recorded successfully.")
    except ValueError as error:
        print(error)


def show_daily_report(clinic_manager):
    print("\n--- Daily Report ---")
    report = clinic_manager.generate_daily_report()

    print(f"Clinic Name: {report['clinic_name']}")
    print(
        f"Total Staff: {report['total_staff']} "
        f"(Nurses: {report['total_nurses']}, Doctors: {report['total_doctors']})"
    )
    print(f"Total Patients Attended Across All Nurses Today: {report['total_patients_attended']}")
    print(f"Top-Performing Nurse: {report['top_nurse']}")
    print(f"Doctor Budget Status: {report['doctor_budget_status']}")
    print(
        f"Total Patients: {report['total_patients']} "
        f"(VIP Patients: {report['total_vip_patients']})"
    )


def launch_dashboard(clinic_manager):     # Open the Tkinter dashboard
    try:
        dashboard = DailyReportDashboard(clinic_manager)
        dashboard.run()
        print("Dashboard closed. Returning to menu...")
    except Exception as error:
        print(f"Could not launch dashboard: {error}")

#TERMINAL MENU
def display_menu():
    print("\n===== Clinic Management System =====")
    print("1. Add Nurse")
    print("2. Add Doctor")
    print("3. Add Regular Patient")
    print("4. Add VIP Patient")
    print("5. View Staff List")
    print("6. View Patient List")
    print("7. Search for a Person by Name")
    print("8. Record a Patient Attended by a Nurse")
    print("9. Show Daily Report in Terminal")
    print("10. Launch Daily Report Dashboard")
    print("11. Exit")

# MAIN PROGRAM
def main():
    clinic_manager = ClinicManager.load_data("City Health Clinic")  # Load saved clinic data if available.
    print("Welcome to the Clinic Management System.")

    while True:
        display_menu()
        choice = input("Enter your choice (1-11): ").strip()

        if choice == "1":
            add_nurse(clinic_manager)
        elif choice == "2":
            add_doctor(clinic_manager)
        elif choice == "3":
            add_regular_patient(clinic_manager)
        elif choice == "4":
            add_vip_patient(clinic_manager)
        elif choice == "5":
            print("\n--- Staff List ---")
            print(clinic_manager.list_all_staff())
        elif choice == "6":
            print("\n--- Patient List ---")
            print(clinic_manager.list_all_patients())
        elif choice == "7":
            search_person(clinic_manager)
        elif choice == "8":
            record_patient_for_nurse(clinic_manager)
        elif choice == "9":
            show_daily_report(clinic_manager)
        elif choice == "10":
            launch_dashboard(clinic_manager)
        elif choice == "11":
            clinic_manager.save_data()
            print("Data saved. Exiting program.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 11.")


if __name__ == "__main__":
    main()