import mysql.connector
from PyQt6.QtWidgets import QWidget, QTableWidget, QVBoxLayout, QTableWidgetItem, QMessageBox

class UserPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("User View - AI Progress")
        self.setGeometry(200, 200, 800, 400)  # Adjusted size for better table view

        # Table to display AI data
        self.ai_table = QTableWidget()
        self.ai_table.setColumnCount(9)  # Adjusted based on your table structure
        self.ai_table.setHorizontalHeaderLabels(["ID", "soort_data", "game_settings_user_ID", "starttijd", "eindtijd", "score", "ai_nummer", "ronde", "datum"])

        # Load AI data
        self.load_ai_data()

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.ai_table)
        self.setLayout(layout)

    def load_ai_data(self):
        try:
            # Connect to the MySQL database
            conn = mysql.connector.connect(
                host='80.57.64.193',
                user='user_060118_0924',
                password='FWaideveLoper365#',  # Replace with your MySQL password
                database='Profielwerkstuk'   # Replace with your MySQL database
            )
            cursor = conn.cursor()

            # Fetch all data from the 'ai' table (no filtering by 'status')
            cursor.execute("SELECT * FROM ai")
            rows = cursor.fetchall()

            # Set row count based on the data returned
            self.ai_table.setRowCount(len(rows))

            # Populate the table with data
            for row_idx, row_data in enumerate(rows):
                for col_idx, data in enumerate(row_data):
                    self.ai_table.setItem(row_idx, col_idx, QTableWidgetItem(str(data)))

            # Close the connection
            cursor.close()
            conn.close()

        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Database Error", f"Error loading data: {err}")
            self.ai_table.setRowCount(0)  # Clear table on error
