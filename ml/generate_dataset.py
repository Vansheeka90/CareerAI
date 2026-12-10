import os
import numpy as np
import pandas as pd

np.random.seed(42)

# Main project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Dataset folder
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


# Synthetic streams and specializations
streams = {
    "BBA": [
        "Finance", "Marketing", "Human Resources",
        "Business Analytics", "International Business"
    ],

    "BCA": [
        "Software Development", "Web Development",
        "Data Science", "Cyber Security"
    ],

    "B.Com": [
        "Accounting", "Finance", "Taxation",
        "Banking", "Business Management"
    ],

    "B.Sc": [
        "Physics", "Chemistry", "Mathematics",
        "Computer Science", "Biotechnology"
    ],

    "BA": [
        "English", "Economics", "Psychology",
        "Political Science", "History"
    ],

    "MCA": [
        "Software Development", "AI & ML",
        "Data Science", "Cloud Computing"
    ]
}


def generate_student_data(stream, specializations, records=1000):

    data = []

    for student in range(records):

        specialization = np.random.choice(specializations)

        cgpa = round(np.random.uniform(4, 10), 2)
        attendance = round(np.random.uniform(40, 100), 2)

        aptitude = np.random.randint(20, 101)
        communication = np.random.randint(20, 101)
        coding = np.random.randint(10, 101)

        projects = np.random.randint(0, 9)
        internships = np.random.randint(0, 5)
        certifications = np.random.randint(0, 8)

        # Synthetic placement score
        score = (
            cgpa * 5
            + attendance * 0.10
            + aptitude * 0.15
            + communication * 0.15
            + coding * 0.10
            + projects * 1.5
            + internships * 2
            + certifications * 0.5
            + np.random.normal(0, 8)
        )

        placement_status = (
            "Placed" if score >= 85 else "Not Placed"
        )

        data.append({
            "Student_ID": f"{stream}_{student + 1:04d}",
            "Stream": stream,
            "Specialization": specialization,
            "CGPA": cgpa,
            "Attendance": attendance,
            "Aptitude": aptitude,
            "Communication": communication,
            "Coding": coding,
            "Projects": projects,
            "Internships": internships,
            "Certifications": certifications,
            "Placement_Status": placement_status
        })

    return pd.DataFrame(data)


# Generate datasets separately
for stream, specializations in streams.items():

    df = generate_student_data(
        stream,
        specializations,
        records=1000
    )

    file_path = os.path.join(
        DATA_DIR,
        f"{stream.lower().replace('.', '')}_placement.csv"
    )

    df.to_csv(file_path, index=False)

    print(f"{stream} dataset generated successfully!")
    print(f"Records: {len(df)}")
    print(f"File: {file_path}")
    print("-" * 40)


print("\nAll synthetic datasets generated successfully!")