from geoalchemy2 import Geography
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Model


class Household(Model):
    __tablename__ = "households"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    # area_id and location are empty until the household fills in its profile after sign up.
    area_id: Mapped[int | None] = mapped_column(ForeignKey("areas.id"), nullable=True)
    location = mapped_column(Geography("POINT", srid=4326), nullable=True)
    landmark: Mapped[str] = mapped_column(String(255), default="")

    user = relationship("User", back_populates="household")
