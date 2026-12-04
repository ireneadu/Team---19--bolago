import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import crypto
from app.core.security import hash_secret, verify_secret
from app.models import Household, OtpCode, Role, User
from app.notifications.sms_adapter import send_sms

CODE_MINUTES = 5
MAX_ATTEMPTS = 3
BLOCK_MINUTES = 15


def _now() -> datetime:
    return datetime.now(UTC)


def get_user_by_phone(db: Session, phone: str) -> User | None:
    phone_hash = crypto.hash_phone(crypto.normalize_phone(phone))
    return db.scalar(select(User).where(User.phone_hash == phone_hash))


def _latest_code(db: Session, phone_hash: str) -> OtpCode | None:
    return db.scalar(
        select(OtpCode).where(OtpCode.phone_hash == phone_hash).order_by(OtpCode.id.desc())
    )


def request_otp(db: Session, phone: str) -> bool:
    """Send a 6 digit code by SMS. Returns False if the number is blocked for now."""
    phone = crypto.normalize_phone(phone)
    phone_hash = crypto.hash_phone(phone)
    last = _latest_code(db, phone_hash)
    if last and last.blocked_until and last.blocked_until > _now():
        return False
    code = f"{secrets.randbelow(10**6):06d}"
    db.add(
        OtpCode(
            phone_hash=phone_hash,
            code_hash=hash_secret(code),
            expires_at=_now() + timedelta(minutes=CODE_MINUTES),
        )
    )
    db.commit()
    send_sms(phone, f"Your BolaGo code is {code}")
    return True


def verify_otp(db: Session, phone: str, code: str) -> bool:
    """Check the code. After 3 wrong tries the number is blocked for 15 minutes."""
    phone_hash = crypto.hash_phone(crypto.normalize_phone(phone))
    otp = _latest_code(db, phone_hash)
    now = _now()
    if otp is None or otp.expires_at < now or (otp.blocked_until and otp.blocked_until > now):
        return False
    if verify_secret(code.strip(), otp.code_hash):
        otp.expires_at = now  # one use only
        db.commit()
        return True
    otp.attempts += 1
    if otp.attempts >= MAX_ATTEMPTS:
        otp.blocked_until = now + timedelta(minutes=BLOCK_MINUTES)
    db.commit()
    return False


def create_household_user(db: Session, full_name: str, phone: str) -> User:
    """Create the user and an empty household. Only call after the consent box was ticked
    and the SMS code was verified (Act 843)."""
    user = User(full_name=full_name, role=Role.HOUSEHOLD.value, consent_accepted_at=_now())
    user.set_phone(phone)
    user.household = Household()
    db.add(user)
    db.commit()
    return user
