
import os
import traceback

from dotenv import load_dotenv
from neo4j import GraphDatabase


# 1. Завантаження змінних середовища
load_dotenv(override=True)

uri = os.getenv("NEO4J_URI")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")
database = os.getenv("NEO4J_DATABASE")


# 2. Перевірка налаштувань
if not all([uri, username, password, database]):
    raise ValueError(
        "Помилка: перевір NEO4J_URI, NEO4J_USERNAME, "
        "NEO4J_PASSWORD та NEO4J_DATABASE у .env"
    )


driver = None

try:
    # 3. Створення драйвера
    print("Connecting to Neo4j Aura...")

    driver = GraphDatabase.driver(
        uri,
        auth=(username, password)
    )

    # 4. Перевірка з'єднання
    driver.verify_connectivity()

    print("SUCCESS: Connected to Neo4j Aura!")

    # 5. Тестовий Cypher-запит
    with driver.session(database=database) as session:

        result = session.run("""
            RETURN
                1 AS test,
                'MovieLens connection OK' AS message,
                datetime() AS server_time
        """)

        record = result.single()

        print("\nDATABASE RESPONSE:")
        print("Test:", record["test"])
        print("Message:", record["message"])
        print("Server time:", record["server_time"])

except Exception:
    print("\nCONNECTION ERROR:")
    traceback.print_exc()

finally:
    if driver:
        driver.close()

    print("\nConnection closed.")
