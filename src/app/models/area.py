from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Model


class Assembly(Model):
    """The Municipal or District Assembly that receives dumping reports."""

    __tablename__ = "assemblies"

    name: Mapped[str] = mapped_column(String(160))
    email: Mapped[str] = mapped_column(String(255))


class Area(Model):
    """A town or neighbourhood trucks serve. Belongs to exactly one assembly."""

    __tablename__ = "areas"

    name: Mapped[str] = mapped_column(String(120))
    district: Mapped[str] = mapped_column(String(120))
    region: Mapped[str] = mapped_column(String(120))
    assembly_id: Mapped[int] = mapped_column(ForeignKey("assemblies.id"))
    # Days trucks serve this area. A subscription can only pick from these.
    pickup_days: Mapped[list[str]] = mapped_column(ARRAY(String(9)), default=list)
