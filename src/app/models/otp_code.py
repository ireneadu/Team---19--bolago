import datetime as dt

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Model


class OtpCode(Model):
    """The 6 digit SMS codes for sign up and log in (US01)."""

    __tablename__ = "otp_codes"

    phone_hash: Mapped[str] = mapped_column(String(64), index=True)  # never store the raw number
    code_hash: Mapped[str] = mapped_column(String(255))
    expires_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True))
    attempts: Mapped[int] = mapped_column(default=0)
    blocked_until: Mapped[dt.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
