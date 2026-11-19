# List to store all student records (each student is represented as a dictionary)
students = []

def calculate_grade_and_status(marks_dict):
    """Calculates percentage, grade, and pass/fail status from subject marks."""
    total_marks = sum(marks_dict.values())
    num_subjects = len(marks_dict)
    percentage = total_marks / num_subjects

    # Check if student failed any individual subject (pass mark = 33)
    failed_any_subject = any(mark < 33 for mark in marks_dict.values())

    if failed_any_subject or percentage < 33:
        grade = "F"
        status = "Fail"
    elif percentage >= 90:
        grade = "A+"
        status = "Pass"
    elif percentage >= 80:
        grade = "A"
        status = "Pass"
    elif percentage >= 70:
        grade = "B"
        status = "Pass"
    elif percentage >= 60:
        grade = "C"
        status = "Pass"
    elif percentage >= 50:
        grade = "D"
        status = "Pass"
    else:
        grade = "E"
        status = "Pass"

    return percentage, grade, status

def add_student():
    """Takes student details and subject-wise marks, then stores them in the list."""
    roll_no = input("Enter Roll Number: ").strip()

    # Prevent duplicate roll numbers
    for student in students:
        if student["roll_no"] == roll_no:
            print("A student with this roll number already exists!")
            return

    name = input("Enter Student Name: ").strip().title()
    subjects = ["Math", "Science", "English", "Hindi", "Computer"]
    marks = {}

    print(f"Enter marks out of 100 for {name}:")
    for subject in subjects:
        while True:
            try:
                score = float(input(f"  {subject}: "))
                if 0 <= score <= 100:
                    marks[subject] = score
                    break
                else:
                    print("  Marks must be between 0 and 100.")
            except ValueError:
                print("  Invalid input. Please enter a valid number.")

    percentage, grade, status = calculate_grade_and_status(marks)

    # Create a dictionary for the student and append it to the students list
    student_record = {
        "roll_no": roll_no,
        "name": name,
        "marks": marks,
        "percentage": percentage,
        "grade": grade,
        "status": status
    }
    students.append(student_record)
    print(f"\nResult added successfully for {name} (Roll No: {roll_no})!")

def search_student():
    """Searches for a student by roll number and displays their full marksheet."""
    roll_no = input("Enter Roll Number to search: ").strip()

    for student in students:
        if student["roll_no"] == roll_no:
            print("\n--- Student Result Card ---")
            print(f"Name       : {student['name']}")
            print(f"Roll No    : {student['roll_no']}")
            print("Subject Marks:")
            for subject, score in student["marks"].items():
                print(f"  {subject:<10}: {score:.1f}")
            print(f"Percentage : {student['percentage']:.2f}%")
            print(f"Grade      : {student['grade']}")
            print(f"Status     : {student['status']}")
            return

    print(f"\nNo student found with Roll Number: {roll_no}")

def print_all_reports():
    """Prints a summary report table for all stored students."""
    print("\n================ ALL STUDENTS REPORT ================")
    if not students:
        print("No student records available.")
        return

    print(f"{'Roll No':<10} | {'Name':<18} | {'Percentage':<11} | {'Grade':<6} | {'Status'}")
    print("-" * 62)
    for s in students:
        print(f"{s['roll_no']:<10} | {s['name']:<18} | {s['percentage']:<10.2f}% | {s['grade']:<6} | {s['status']}")

def main():
    while True:
        print("\n====== STUDENT RESULT MANAGEMENT ======")
        print("1. Add Student Result")
        print("2. Search Student by Roll Number")
        print("3. Print Report for All Students")
        print("4. Exit")

        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            search_student()
        elif choice == "3":
            print_all_reports()
        elif choice == "4":
            print("Exiting Student Result Management. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 4.")

if __name__ == "__main__":
    main()
