"""14-dars uy vazifasi: oxirgi beshta daftar.

Ishga tushirish (loyiha ildizida):
    uv run python -m asaxiy.lab14_uy_vazifasi
"""

from datetime import datetime

from sqlmodel import Session, select

from .database import make_engine
from .models import Buyurtma, BuyurtmaQatori, Kategoriya, Mahsulot, Mijoz
from .schemas import BuyurtmaSorovi, SavatQatori
from .service import buyurtma_ber


def tayyorlash(engine) -> tuple[int, int]:
    """Har ishga tushganda YANGI mahsulot va sinov mijozini yaratadi."""
    belgi = datetime.now().strftime("%Y%m%d%H%M%S")
    with Session(engine, expire_on_commit=False) as session:
        with session.begin():
            kategoriya = session.exec(
                select(Kategoriya).order_by(Kategoriya.id)
            ).first()
            if kategoriya is None:
                kategoriya = Kategoriya(nomi="Daftarlar")
                session.add(kategoriya)
                session.flush()

            mahsulot = Mahsulot(
                nomi=f"Uy vazifasi daftari {belgi}",
                narxi=10_000,
                ombor_qoldigi=5,
                kategoriya_id=kategoriya.id,
            )
            mijoz = Mijoz(
                ism="Sinov",
                familiya="Mijoz",
                telefon=f"+998-test-{belgi}",  # UNIQUE bo'lgani uchun vaqt belgisi
                manzil="Toshkent",
            )
            session.add_all([mahsulot, mijoz])
            session.flush()
            assert mahsulot.id is not None and mijoz.id is not None
            return mahsulot.id, mijoz.id


def qoldiq(engine, mahsulot_id: int) -> int:
    with Session(engine) as session:
        mahsulot = session.get(Mahsulot, mahsulot_id)
        assert mahsulot is not None
        return mahsulot.ombor_qoldigi


def urinish(engine, raqam: int, mijoz_id: int, mahsulot_id: int, soni: int) -> None:
    sorov = BuyurtmaSorovi(
        mijoz_id=mijoz_id,
        qatorlar=[SavatQatori(mahsulot_id=mahsulot_id, soni=soni)],
    )
    try:
        buyurtma = buyurtma_ber(engine, sorov)
        print(
            f"{raqam}-urinish ({soni} dona): OK — buyurtma #{buyurtma.id}, "
            f"{buyurtma.umumiy_summa} so'm"
        )
    except ValueError as xato:
        print(f"{raqam}-urinish ({soni} dona): RAD ETILDI — {xato}")
    print(f"   qoldiq: {qoldiq(engine, mahsulot_id)}")


def natija(engine, mahsulot_id: int) -> None:
    with Session(engine) as session:
        qatorlar = session.exec(
            select(Buyurtma, BuyurtmaQatori)
            .join(BuyurtmaQatori, BuyurtmaQatori.buyurtma_id == Buyurtma.id)
            .where(BuyurtmaQatori.mahsulot_id == mahsulot_id)
            .order_by(Buyurtma.id)
        ).all()
    print("\nShu mahsulot bo'yicha saqlangan buyurtmalar:")
    for buyurtma, qator in qatorlar:
        print(
            f"  #{buyurtma.id}: {qator.soni} dona × {qator.narxi} = "
            f"{buyurtma.umumiy_summa} so'm"
        )
    assert len(qatorlar) == 2, "Rad etilgan urinish buyurtma yaratmasligi kerak"


def main() -> None:
    engine = make_engine()
    mahsulot_id, mijoz_id = tayyorlash(engine)
    print(f"Mahsulot #{mahsulot_id}, mijoz #{mijoz_id}, boshlang'ich qoldiq: 5\n")

    urinish(engine, 1, mijoz_id, mahsulot_id, 3)  # 5 -> 2, 30000
    urinish(engine, 2, mijoz_id, mahsulot_id, 4)  # xato, 2 qoladi
    urinish(engine, 3, mijoz_id, mahsulot_id, 2)  # 2 -> 0, 20000

    natija(engine, mahsulot_id)


if __name__ == "__main__":
    main()
