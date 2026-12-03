from datetime import datetime as dt_datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Record(Base):
    __tablename__ = "client"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[int] = mapped_column(Integer, nullable=False)
    business: Mapped[str] = mapped_column(String(255), nullable=False)
    meeting_date: Mapped[dt_datetime] = mapped_column(DateTime(timezone=True), nullable=False)
