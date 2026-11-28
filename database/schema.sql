CREATE DATABASE IF NOT EXISTS skillorbit_db;
USE skillorbit_db;


# student basic information 
CREATE TABLE students (
student_id INT AUTO_INCREMENT PRIMARY KEY,
full_name VARCHAR(100) NOT NULL,
email VARCHAR(150) UNIQUE NOT NULL,
phone VARCHAR(15),
city VARCHAR(100),
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

# academic information
CREATE TABLE academic_details (
academic_id INT AUTO_INCREMENT PRIMARY KEY,
student_id INT NOT NULL,
college_name VARCHAR(150),
degree VARCHAR(100),
branch VARCHAR(100),
current_year INT,
cgpa DECIMAL(4,2),
FOREIGN KEY (student_id) REFERENCES students(student_id)
ON DELETE CASCADE
);

# skills table
CREATE TABLE student_skills (
skill_id INT AUTO_INCREMENT PRIMARY KEY,
student_id INT NOT NULL,
skill_name VARCHAR(100) NOT NULL,
skill_type ENUM('Technical', 'Soft') NOT NULL,

FOREIGN KEY (student_id) REFERENCES students(student_id)
ON DELETE CASCADE
);

# project details
CREATE TABLE student_projects (
project_id INT AUTO_INCREMENT PRIMARY KEY,
student_id INT NOT NULL,
project_name VARCHAR(150) NOT NULL,
description TEXT,
technologies TEXT,

FOREIGN KEY (student_id) REFERENCES students(student_id)
ON DELETE CASCADE
);

#certification details
CREATE TABLE student_certifications (
certification_id INT AUTO_INCREMENT PRIMARY KEY,
student_id INT NOT NULL,
certification_name VARCHAR(150) NOT NULL,
issuing_organization VARCHAR(150),
completion_date DATE,

FOREIGN KEY (student_id) REFERENCES students(student_id)
ON DELETE CASCADE
);

# career preference table
CREATE TABLE career_preferences (
preference_id INT AUTO_INCREMENT PRIMARY KEY,
student_id INT NOT NULL,
preferred_domain VARCHAR(100),
preferred_role VARCHAR(100),
preferred_location VARCHAR(100),
work_preference ENUM('Remote','On-site','Hybrid','Any') DEFAULT 'Any',

FOREIGN KEY (student_id) REFERENCES students(student_id)
ON DELETE CASCADE
);

SHOW TABLES;