from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core import crypto
from app.core.database import Model
from app.models.enums import Role


class User(Model):
    """Everyone who logs in. One table with a role. Log in is by SMS code (no password)."""

    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(String(120))
    # Phone is encrypted (Act 843). phone_hash is a keyed hash used to find a user by phone.
    phone_encrypted: Mapped[str] = mapped_column(Text)
    phone_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default=Role.HOUSEHOLD.value)
    assembly_id: Mapped[int | None] = mapped_column(ForeignKey("assemblies.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    consent_accepted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    household = relationship("Household", back_populates="user", uselist=False)

    @property
    def phone(self) -> str:
        return crypto.decrypt(self.phone_encrypted)

    def set_phone(self, phone: str) -> None:
        phone = crypto.normalize_phone(phone)
        self.phone_encrypted = crypto.encrypt(phone)
        self.phone_hash = crypto.hash_phone(phone)
