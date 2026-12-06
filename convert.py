
import csv
from pathlib import Path

BASE_DIR = Path(__file__).parent
SOURCE_DIR = BASE_DIR / "ml-1m"
OUTPUT_DIR = BASE_DIR / "import"

OUTPUT_DIR.mkdir(exist_ok=True)


def convert_file(source_name, output_name, headers, max_split):
    source_path = SOURCE_DIR / source_name
    output_path = OUTPUT_DIR / output_name

    rows_count = 0

    with open(source_path, "r", encoding="latin-1") as source:
        with open(output_path, "w", encoding="utf-8", newline="") as output:

            writer = csv.writer(output)
            writer.writerow(headers)

            for line in source:
                values = line.rstrip("\n\r").split("::", max_split)

                writer.writerow(values)
                rows_count += 1

    print(f"{output_name}: {rows_count} rows converted")


def main():
    convert_file(
        "movies.dat",
        "movies.csv",
        ["movieId", "title", "genres"],
        2
    )

    convert_file(
        "users.dat",
        "users.csv",
        ["userId", "gender", "age", "occupation", "zipCode"],
        4
    )

    convert_file(
        "ratings.dat",
        "ratings.csv",
        ["userId", "movieId", "rating", "timestamp"],
        3
    )


if __name__ == "__main__":
    main()
