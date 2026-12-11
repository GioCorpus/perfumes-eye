import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Connect to postgres database to create/drop databases
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    user="perfumes_eye",
    password="localdev123",
    database="perfumes_eye",
)
conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
cur = conn.cursor()

# Drop and create empty test database
cur.execute("DROP DATABASE IF EXISTS perfumes_eye_test_empty;")
cur.execute("CREATE DATABASE perfumes_eye_test_empty;")
print("Database perfumes_eye_test_empty created successfully")

cur.close()
conn.close()
