import mysql.connector

def create_db():
    # Connect to MySQL Server (make sure MySQL server is running)
    conn = mysql.connector.connect(
        host="localhost",       # change if hosted elsewhere
        user="your_username",   # replace with your MySQL username
        password="your_password"  # replace with your MySQL password
    )

    cursor = conn.cursor()

    # Create database if not exists
    cursor.execute("CREATE DATABASE IF NOT EXISTS kaladarshini")

    # Select the database
    conn.database = "kaladarshini"

    # Create contact table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contact (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL,
            message TEXT NOT NULL
        )
    ''')

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255),
            email VARCHAR(255) UNIQUE,
            password VARCHAR(2s55)
        )
    ''')

    # Create admissions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admissions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255),
            email VARCHAR(255),
            phone VARCHAR(20),
            date DATE,
            standard VARCHAR(50),
            age INT
        )
    ''')

    conn.commit()
    cursor.close()
    conn.close()
    print("✅ MySQL database 'kaladarshini' and all tables created successfully.")

if __name__ == "__main__":
    create_db()
