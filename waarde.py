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

        # Create the AI table if it doesn't exist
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
        print("Table created successfully.")
    except mysql.connector.Error as e:
        print(f"An error occurred: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def save_ai_state(game_settings, user_ID, starttijd, eindtijd, score, ai_nummer, ronde, datum):
    try:
        # Connect to MySQL database
        conn = mysql.connector.connect(
            host='80.57.64.193',
            user='user_060118_0924',
            password='FWaideveLoper365#',
            database='Profielwerkstuk'
        )
        cursor = conn.cursor()

        # Insert the current AI state into the table
        cursor.execute('''
            INSERT INTO ai (game_settings, user_ID, starttijd, eindtijd, score, ai_nummer, ronde, datum)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ''', (game_settings, user_ID, starttijd, eindtijd, score, ai_nummer, ronde, datum))

        conn.commit()
        print("AI state saved successfully.")
    except mysql.connector.Error as e:
        print(f"An error occurred: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def load_ai_state():
    try:
        # Connect to MySQL database
        conn = mysql.connector.connect(
            host='80.57.64.193',
            user='user_060118_0924',
            password='FWaideveLoper365#',
            database='Profielwerkstuk'
        )
        cursor = conn.cursor()

        # Fetch the last saved AI state
        cursor.execute('SELECT * FROM ai ORDER BY ai_ID DESC LIMIT 1')
        result = cursor.fetchone()

        if result:
            ai_ID, game_settings, user_ID, starttijd, eindtijd, score, ai_nummer, ronde, datum = result
            print("Loaded AI state successfully.")
            return {
                "game_settings": game_settings,
                "user_ID": user_ID,
                "starttijd": starttijd,
                "eindtijd": eindtijd,
                "score": score,
                "ai_nummer": ai_nummer,
                "ronde": ronde,
                "datum": datum
            }
        else:
            print("No saved AI state found.")
            return None

    except mysql.connector.Error as e:
        print(f"An error occurred: {e}")
        return None
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# Example usage (this can be removed if you don't need to create a table when running waarde.py alone)
if __name__ == "__main__":
    create_ai_table()
