from pydantic import ValidationError
from sqlmodel import Session, select
from .crud import kategoriya_yaratish
from .schemas import KategoriyaKirish
from .database import make_engine
from .models import Kategoriya
from .schemas import MahsulotKirish, MahsulotYangilash
from .crud import (
    mahsulot_yaratish,
    mahsulot_olish,
    mahsulot_yangilash,
    mahsulot_ochirish,
)

KATEGORIYA_NOMI = "Yozuv anjomlari" # DBeaver'dagi mos kategoriya nomi


def main():
    engine = make_engine()
    print("Baza:", engine.url.database)  # asaxiy_db chiqishi kerak

    with Session(engine) as session:
        kategoriya = session.exec(
            select(Kategoriya).where(Kategoriya.nomi == KATEGORIYA_NOMI)
        ).first()
        if kategoriya is None:
            kategoriya = kategoriya_yaratish(
                session, KategoriyaKirish(nomi=KATEGORIYA_NOMI)
            )
            print("Kategoriya yaratildi:", kategoriya.id, kategoriya.nomi)

        # 1) Qo'shish
        qalam = mahsulot_yaratish(
            session,
            MahsulotKirish(
                kategoriya_id=kategoriya.id,
                nomi="Rangli qalam",
                narxi=18000,
                ombor_qoldigi=10,
            ),
        )
        qalam_id = qalam.id
        print("Yaratildi, ID:", qalam_id)

        # 2) Topib ko'rsatish
        p = mahsulot_olish(session, qalam_id)
        print("Topildi:", p.id, p.nomi, p.narxi, p.ombor_qoldigi)

        # 3) Faqat narxni yangilash
        mahsulot_yangilash(session, qalam_id, MahsulotYangilash(narxi=20000))
        p = mahsulot_olish(session, qalam_id)
        print("Yangilandi:", p.nomi, p.narxi, p.ombor_qoldigi)

        # 4) Sinov mahsuloti: yaratish va o'chirish
        sinov = mahsulot_yaratish(
            session,
            MahsulotKirish(
                kategoriya_id=kategoriya.id,
                nomi="Sinov mahsuloti",
                narxi=1000,
                ombor_qoldigi=1,
            ),
        )
        sinov_id = sinov.id
        mahsulot_ochirish(session, sinov_id)
        try:
            mahsulot_olish(session, sinov_id)
        except ValueError as xato:
            print("Sinov o'chirildi:", xato)

        # 5) "Rangli qalam" qolganini tekshirish
        p = mahsulot_olish(session, qalam_id)
        print("Oxirgi holat:", p.id, p.nomi, p.narxi, p.ombor_qoldigi)

        # 6) narxi=0 bilan urinish
        try:
            mahsulot_yaratish(
                session,
                MahsulotKirish(
                    kategoriya_id=kategoriya.id,
                    nomi="Nol narxli",
                    narxi=0,
                    ombor_qoldigi=1,
                ),
            )
            print("DIQQAT: narxi=0 qabul qilindi!")
        except ValidationError as xato:
            e = xato.errors()[0]
            print("narxi=0 rad etildi:", e["loc"], "-", e["msg"])


if __name__ == "__main__":
    main()