import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    user="perfumes_eye",
    password="localdev123",
    database="perfumes_eye_test_empty",
)
conn.autocommit = True
cur = conn.cursor()

# Check alembic version
try:
    cur.execute("SELECT version_num FROM alembic_version;")
    version = cur.fetchone()
    print(f"Alembic version: {version}")
except Exception:
    print("Alembic version table: NOT FOUND")

# Check if inventorysource enum exists
cur.execute("SELECT typname FROM pg_type WHERE typname = 'inventorysource';")
enum_type = cur.fetchone()
print(f"inventorysource enum: {enum_type}")

# Check product_variants table structure
cur.execute("""
    SELECT column_name, data_type, udt_name 
    FROM information_schema.columns 
    WHERE table_name = 'product_variants' AND column_name = 'inventory_source';
""")
col = cur.fetchone()
print(f"product_variants.inventory_source: {col}")

# Check all tables
cur.execute("""
    SELECT table_name FROM information_schema.tables 
    WHERE table_schema = 'public' ORDER BY table_name;
""")
tables = cur.fetchall()
print(f"Tables: {tables}")

cur.close()
conn.close()
