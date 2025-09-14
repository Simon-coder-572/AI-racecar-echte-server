import mysql.connector
from PyQt6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox

class SettingsPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Settings Panel")
        self.setGeometry(200, 200, 400, 300)

        # Elements
        self.label_round = QLabel(self)
        self.round_input = QLineEdit(self)
        self.round_input.setPlaceholderText("Enter new round number")
        self.test_next_round_button = QPushButton("Test Next AI Round", self)
        self.test_next_round_button.clicked.connect(self.test_next_round)
        self.update_round_button = QPushButton("Update Round", self)
        self.update_round_button.clicked.connect(self.update_round)

        # Load current round
        self.load_current_round()

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.label_round)
        layout.addWidget(self.round_input)
        layout.addWidget(self.update_round_button)
        layout.addWidget(self.test_next_round_button)
        self.setLayout(layout)

    def load_current_round(self):
        """Load the current round from the MySQL database."""
        try:
            conn = mysql.connector.connect(
                host='80.57.64.193',
                user='user_060118_0924',
                password='FWaideveLoper365#',  # Replace with your MySQL password
                database='Profielwerkstuk'   # Replace with your MySQL database
            )
            cursor = conn.cursor()
            cursor.execute("SELECT current_round FROM round_info ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()

            if result:
                self.label_round.setText(f"Current Round: {result[0]}")
            else:
                self.label_round.setText("Current Round: Not Available")
        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"Error: {err}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def update_round(self):
        """Update the current round in the MySQL database based on user input."""
        new_round = self.round_input.text().strip()

        if not new_round.isdigit():
            QMessageBox.warning(self, "Error", "Please enter a valid number for the round!")
            return

        try:
            conn = mysql.connector.connect(
                host='80.57.64.193',
                user='user_060118_0924',
                password='FWaideveLoper365#',
                database='Profielwerkstuk'
            )
            cursor = conn.cursor()
            cursor.execute("UPDATE round_info SET current_round = %s WHERE id = 1", (new_round,))
            conn.commit()
            QMessageBox.information(self, "Success", "Round updated successfully!")
        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"Error: {err}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

        self.load_current_round()
        self.round_input.clear()  # Clear the input field

    def test_next_round(self):
        """Automatically start the next AI round."""
        try:
            conn = mysql.connector.connect(
                host='80.57.64.193',
                user='user_060118_0924',
                password='FWaideveLoper365#',
                database='Profielwerkstuk'
            )
            cursor = conn.cursor()
            cursor.execute("SELECT current_round FROM round_info ORDER BY id DESC LIMIT 1")
            current_round = cursor.fetchone()

            if current_round:
                new_round = current_round[0] + 1
            else:
                new_round = 1
            
            cursor.execute("INSERT INTO round_info (current_round) VALUES (%s)", (new_round,))
            conn.commit()
            QMessageBox.information(self, "Next Round", f"AI Round {new_round} is now starting!")
        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"Error: {err}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

        self.load_current_round()  # Reload the current round
