import mysql.connector

def create_ai_table():
    try:
        # Connect to MySQL database
        conn = mysql.connector.connect(
            host='80.57.64.193',
            user='user_060118_0924',
            password='FWaideveLoper365#',  # Replace with your MySQL password
            database='Profielwerkstuk'   # Replace with your MySQL database
        )
        cursor = conn.cursor()

        # Create table structure based on the image provided
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ai (
            ai_ID INT AUTO_INCREMENT PRIMARY KEY,
            game_settings VARCHAR(255) NOT NULL,
            user_ID INT NOT NULL,
            starttijd TIME,
            eindtijd TIME,
            score INT,
            ai_nummer TINYINT,
            ronde INT,
            datum DATE
        )
        ''')
        conn.commit()
        print("Table created successfully based on the provided structure.")
    except mysql.connector.Error as e:
        print(f"An error occurred: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def insert_sample_data():
    try:
        # Connect to MySQL database
        conn = mysql.connector.connect(
            host='80.57.64.193',
            user='user_060118_0924',
            password='FWaideveLoper365#',  # Replace with your MySQL password
            database='Profielwerkstuk'   # Replace with your MySQL database
        )
        cursor = conn.cursor()

        # Delete existing records from the ai table
        cursor.execute('DELETE FROM ai')
        conn.commit()
        print("Existing records deleted from the AI table.")

        # Sample data to insert (adjust as needed)
        sample_data = [
            ("Settings1", 10, "12:00:00", "12:30:00", 100, 5, 1, "2024-10-10"),
        ]

        # Insert sample data
        cursor.executemany('''
            INSERT INTO ai (game_settings, user_ID, starttijd, eindtijd, score, ai_nummer, ronde, datum)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ''', sample_data)

        conn.commit()
        print("Sample data has been inserted into the AI table.")
    except mysql.connector.Error as e:
        print(f"An error occurred: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    create_ai_table()   # Create the AI table if it doesn't exist
    insert_sample_data() # Insert sample data into the AI table
