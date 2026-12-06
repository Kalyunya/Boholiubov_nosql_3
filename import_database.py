
import csv
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "import"

load_dotenv(BASE_DIR / ".env", override=True)

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE")

BATCH_SIZE = 2000


# ==================================================
# 2. BATCH TRANSACTION
# ==================================================

def run_batch(tx, query, rows):
    result = tx.run(query, rows=rows)
    result.consume()


def process_csv(session, filename, query):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    total = 0
    batch = []

    with open(file_path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            batch.append(row)

            if len(batch) >= BATCH_SIZE:
                session.execute_write(run_batch, query, batch)
                total += len(batch)
                batch.clear()

        if batch:
            session.execute_write(run_batch, query, batch)
            total += len(batch)

    print(f"{filename}: {total:,} records processed")


# ==================================================
# 3. IMPORT USERS
# ==================================================

def import_users(session):
    query = """
    UNWIND $rows AS row

    MERGE (u:User {userId: toInteger(row.userId)})

    SET u.gender = row.gender,
        u.age = toInteger(row.age),
        u.occupation = toInteger(row.occupation),
        u.zipCode = row.zipCode
    """

    process_csv(session, "users.csv", query)


# ==================================================
# 4. IMPORT MOVIES AND GENRES
# ==================================================

def import_movies(session):
    query = """
    UNWIND $rows AS row

    MERGE (m:Movie {movieId: toInteger(row.movieId)})

    SET m.title = row.title

    WITH m, row

    UNWIND split(row.genres, '|') AS genreName

    MERGE (g:Genre {name: genreName})

    MERGE (m)-[:HAS_GENRE]->(g)
    """

    process_csv(session, "movies.csv", query)


# ==================================================
# 5. IMPORT RATINGS
# ==================================================

def import_ratings(session):
    query = """
    UNWIND $rows AS row

    MATCH (u:User {userId: toInteger(row.userId)})
    MATCH (m:Movie {movieId: toInteger(row.movieId)})

    MERGE (u)-[r:RATED]->(m)

    SET r.rating = toInteger(row.rating),
        r.timestamp = toInteger(row.timestamp)
    """

    process_csv(session, "ratings.csv", query)


# ==================================================
# 6. CREATE CONSTRAINTS AND INDEXES
# ==================================================

def create_schema(session):

    schema_queries = [
        """
        CREATE CONSTRAINT user_id IF NOT EXISTS
        FOR (u:User)
        REQUIRE u.userId IS UNIQUE
        """,

        """
        CREATE CONSTRAINT movie_id IF NOT EXISTS
        FOR (m:Movie)
        REQUIRE m.movieId IS UNIQUE
        """,

        """
        CREATE CONSTRAINT genre_name IF NOT EXISTS
        FOR (g:Genre)
        REQUIRE g.name IS UNIQUE
        """,

        """
        CREATE INDEX movie_title IF NOT EXISTS
        FOR (m:Movie)
        ON (m.title)
        """
    ]

    for query in schema_queries:
        session.run(query).consume()

    print("Constraints and indexes created")


# ==================================================
# 7. VERIFY IMPORT
# ==================================================

def verify_import(session):

    query = """
    MATCH (u:User)
    WITH count(u) AS users

    MATCH (m:Movie)
    WITH users, count(m) AS movies

    MATCH (g:Genre)
    WITH users, movies, count(g) AS genres

    MATCH ()-[r:RATED]->()
    WITH users, movies, genres, count(r) AS ratings

    MATCH ()-[h:HAS_GENRE]->()
    RETURN users, movies, genres, ratings,
           count(h) AS genre_relationships
    """

    record = session.run(query).single()

    print("\n========== IMPORT VERIFICATION ==========")
    print(f"Users:               {record['users']:,}")
    print(f"Movies:              {record['movies']:,}")
    print(f"Genres:              {record['genres']:,}")
    print(f"Ratings:             {record['ratings']:,}")
    print(f"HAS_GENRE relations: {record['genre_relationships']:,}")
    print("==========================================")


# ==================================================
# 8. MAIN
# ==================================================

def main():

    if not all([URI, USERNAME, PASSWORD, DATABASE]):
        raise ValueError(
            "Check NEO4J_URI, NEO4J_USERNAME, "
            "NEO4J_PASSWORD and NEO4J_DATABASE in .env"
        )

    driver = GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )

    try:
        driver.verify_connectivity()

        print("Connected to Neo4j Aura")

        with driver.session(database=DATABASE) as session:

            create_schema(session)

            print("\nImporting users...")
            import_users(session)

            print("\nImporting movies and genres...")
            import_movies(session)

            print("\nImporting ratings...")
            import_ratings(session)

            verify_import(session)

        print("\nIMPORT COMPLETED SUCCESSFULLY")

    finally:
        driver.close()
        print("Connection closed")


if __name__ == "__main__":
    main()
