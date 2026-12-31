CREATE DATABASE IF NOT EXISTS student_portal
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE student_portal;

CREATE TABLE IF NOT EXISTS student (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS course (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS enrollment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_enrollment (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES course(id) ON DELETE CASCADE
);

INSERT INTO course (title, description) VALUES
('Advanced Web Development', 'Build full-stack web apps with Flask, MySQL, AJAX, and Bootstrap.'),
('Database Systems', 'Relational database design, SQL queries, indexing, and transactions.'),
('Software Engineering', 'Software lifecycle, architecture patterns, testing, and version control.'),
('Computer Networks', 'TCP/IP protocols, HTTP/HTTPS, routing, and network security basics.'),
('Distributed Systems', 'Architecture of distributed apps, message brokers, replication, and fault tolerance.'),
('Mobile Application Development', 'Design and build cross-platform mobile apps with local storage and REST APIs.'),
('Machine Learning', 'Supervised and unsupervised learning models, evaluation metrics, and data preprocessing.'),
('Cybersecurity Fundamentals', 'Web security, authentication, encryption, common vulnerabilities, and defense practices.'),
('Cloud Computing', 'Virtualization, containers, cloud deployment models, and scalable web hosting.');