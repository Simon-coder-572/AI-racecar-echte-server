import sys
import mysql.connector
import hashlib
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from settings import SettingsPanel
from main import MainApp
from userwatch import UserPanel

# Database initialization for MySQL
def init_db():
    try:
        # Establish a connection to MySQL
        conn = mysql.connector.connect(
            host='80.57.64.193',      # Use your host name
            user='user_060118_0924',           # Your MySQL user
            password='FWaideveLoper365#',   # Your MySQL password
            database='Profielwerkstuk'    # The name of your database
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

        # Add default admin user if it doesn't exist
        cursor.execute("SELECT * FROM admin WHERE username = 'admin'")
        if cursor.fetchone() is None:
            hashed_password = hashlib.sha256('admin'.encode()).hexdigest()
            cursor.execute("INSERT INTO admin (username, password) VALUES (%s, %s)", ('admin', hashed_password))
        
        conn.commit()
    except mysql.connector.Error as e:
        print(f"Database Error: {e}")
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

        try:
            conn = mysql.connector.connect(
                host='80.57.64.193',
                user='user_060118_0924',
                password='FWaideveLoper365#',
                database='Profielwerkstuk'
            )
            cursor = conn.cursor()

            # Check if the user is an admin or a regular user
            cursor.execute("SELECT * FROM admin WHERE username = %s AND password = %s", (username, hashed_password))
            admin_result = cursor.fetchone()

            if admin_result:
                self.show_admin_options()
            else:
                cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, hashed_password))
                user_result = cursor.fetchone()
                if user_result:
                    self.user_panel = UserPanel()
                    self.user_panel.show()
                    self.close()  # Close the login window
                else:
                    QMessageBox.warning(self, "Error", "Invalid credentials!")

        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Database Error", f"Error connecting to the database: {e}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def show_admin_options(self):
        msg_box = QMessageBox()
        msg_box.setWindowTitle("Admin Options")
        msg_box.setText("Choose an admin option:")
        settings_btn = msg_box.addButton("Settings Panel", QMessageBox.ButtonRole.ActionRole)
        main_btn = msg_box.addButton("Main App", QMessageBox.ButtonRole.ActionRole)
        msg_box.exec()

        if msg_box.clickedButton() == settings_btn:
            self.settings_panel = SettingsPanel()
            self.settings_panel.show()
        elif msg_box.clickedButton() == main_btn:
            self.main_app = MainApp()
            self.main_app.show()

        self.close()  # Close the login window

# Main Entry Point
if __name__ == "__main__":
    init_db()  # Initialize the database and tables
    app = QApplication(sys.argv)
    login_window = LoginApp()
    login_window.show()
    sys.exit(app.exec())
