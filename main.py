import sys
import hashlib
import mysql.connector
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from settings import SettingsPanel
from userwatch import UserPanel

# Database initialization for MySQL
def init_db():
    try:
        # Connect to MySQL database
        conn = mysql.connector.connect(
            host='80.57.64.193',      # MySQL server host
            user='user_060118_0924',           # MySQL user
            password='FWaideveLoper365#',  # MySQL password
            database='Profielwerkstuk'   # MySQL database name
        )
        cursor = conn.cursor()

        # Create admin table if it doesn't exist
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) UNIQUE,
            password VARCHAR(255)
        )
        ''')

        # Create users table if it doesn't exist
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) UNIQUE,
            password VARCHAR(255)
        )
        ''')

        # Create round_info table if it doesn't exist
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS round_info (
            id INT AUTO_INCREMENT PRIMARY KEY,
            current_round INT
        )
        ''')

        # Add default admin user if it doesn't exist
        cursor.execute("SELECT * FROM admin WHERE username = 'admin'")
        if cursor.fetchone() is None:
            hashed_password = hashlib.sha256('admin'.encode()).hexdigest()
            cursor.execute("INSERT INTO admin (username, password) VALUES (%s, %s)", ('admin', hashed_password))

        # Add test user if it doesn't exist
        cursor.execute("SELECT * FROM users WHERE username = 'user'")
        if cursor.fetchone() is None:
            hashed_password = hashlib.sha256('user'.encode()).hexdigest()
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", ('user', hashed_password))

        # Insert round information if it doesn't exist
        cursor.execute("SELECT * FROM round_info LIMIT 1")
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO round_info (current_round) VALUES (1)")

        conn.commit()

    except mysql.connector.Error as err:
        print(f"Database Error: {err}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# Login screen
class LoginApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Management System - Login")
        self.setGeometry(200, 200, 400, 200)

        # Labels, Inputs, and Buttons
        self.label = QLabel("Login:")
        self.username_input = QLineEdit(self)
        self.username_input.setPlaceholderText("Username")
        self.password_input = QLineEdit(self)
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.handle_login)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(self.login_button)
        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Username or password cannot be empty!")
            return

        # Hash the password
        hashed_password = hashlib.sha256(password.encode()).hexdigest()

        # Connect to the MySQL database
        try:
            conn = mysql.connector.connect(
                host='80.57.64.193',
                user='user_060118_0924',
                password='FWaideveLoper365#',
                database='Profielwerkstuk'
            )
            cursor = conn.cursor()

            # Check if it's an admin or user
            cursor.execute("SELECT * FROM admin WHERE username = %s AND password = %s", (username, hashed_password))
            admin_result = cursor.fetchone()

            if admin_result:
                # Admin login, redirect to admin options
                self.show_admin_options()
            else:
                # Check if the user is a regular user
                cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, hashed_password))
                user_result = cursor.fetchone()
                if user_result:
                    self.user_panel = UserPanel()
                    self.user_panel.show()
                    self.close()  # Close the login window
                else:
                    QMessageBox.warning(self, "Error", "Invalid credentials!")

            conn.close()

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"Error connecting to the database: {err}")

    def show_admin_options(self):
        # Admin has the option to go to the settings panel or next AI round
        msg_box = QMessageBox()
        msg_box.setWindowTitle("Admin Options")
        msg_box.setText("Choose an admin option:")
        settings_btn = msg_box.addButton("Settings Panel", QMessageBox.ButtonRole.ActionRole)
        next_round_btn = msg_box.addButton("Test Next AI Round", QMessageBox.ButtonRole.ActionRole)
        msg_box.exec()

        if msg_box.clickedButton() == settings_btn:
            self.settings_panel = SettingsPanel()
            self.settings_panel.show()
        elif msg_box.clickedButton() == next_round_btn:
            self.next_ai_round()

        self.close()  # Close the login window

    def next_ai_round(self):
        # Show the current round of AI
        conn = mysql.connector.connect(
            host='80.57.64.193',
            user='user_060118_0924',
            password='FWaideveLoper365#',
            database='Profielwerkstuk'
        )
        cursor = conn.cursor()
        cursor.execute("SELECT current_round FROM round_info LIMIT 1")
        current_round = cursor.fetchone()[0]

        QMessageBox.information(self, "Current Round", f"The current AI round is: {current_round}")
        conn.close()

# Main Entry Point
if __name__ == "__main__":
    # Initialize the database
    init_db()

    # Start the application
    app = QApplication(sys.argv)
    login_window = LoginApp()
    login_window.show()
    sys.exit(app.exec())
