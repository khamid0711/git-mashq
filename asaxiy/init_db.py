from .database import create_db_and_tables, make_engine


def main() -> None:
    engine = make_engine(echo=True)
    create_db_and_tables(engine)
    print("Jadvallar muvaffaqiyatli yaratildi.")


if __name__ == "__main__":
    main()
