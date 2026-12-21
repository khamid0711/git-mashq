# from sqlalchemy import text
# from .database import make_engine
#
# engine = make_engine()
# with engine.connect() as connection:
#     baza_nomi = connection.execute(text("SELECT current_database()")).scalar_one()
#     print(baza_nomi)
# engine.dispose()
from sqlalchemy import text
from sqlmodel import Session
from .database import make_engine


def main() -> None:
    engine = make_engine()
    with Session(engine) as session:
        result = session.exec(text("SELECT version()")).one()
        print("PostgreSQL ulanish muvaffaqiyatli:", result[0])


if __name__ == "__main__":
    main()