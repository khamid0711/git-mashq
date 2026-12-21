from pydantic import BaseModel, Field, field_validator


class SavatQatori(BaseModel):
    mahsulot_id: int = Field(gt=0)
    soni: int = Field(gt=0)


class BuyurtmaSorovi(BaseModel):
    mijoz_id: int = Field(gt=0)
    qatorlar: list[SavatQatori] = Field(min_length=1)

    @field_validator("qatorlar")
    @classmethod
    def takror_mahsulot_yoq(cls, qatorlar: list[SavatQatori]) -> list[SavatQatori]:
        idlar = [q.mahsulot_id for q in qatorlar]
        if len(idlar) != len(set(idlar)):
            raise ValueError("Bitta mahsulot savatda ikki qatorda bo'lmasin")
        return qatorlar
