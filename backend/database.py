import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    return psycopg.connect(DATABASE_URL)


def save_log(original_log, rule_based_analysis, analysis):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO logs (original_log, rule_based_analysis, analysis)
        VALUES (%s, %s, %s)
        """,
        (original_log, rule_based_analysis, analysis)
    )

    connection.commit()

    cursor.close()
    connection.close()


def get_logs(limit, offset):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        SELECT id, original_log, rule_based_analysis, analysis, created_at
        FROM logs
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """,
        (limit, offset)
    )
    logs = cursor.fetchall()

    cursor.close()
    connection.close()

    return logs
def get_total_logs():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM logs")

    total = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return total