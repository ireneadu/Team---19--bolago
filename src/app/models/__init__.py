"""All SQLAlchemy models live here so Alembic and foreign keys see them in one place.
They follow docs/data-model.md. Keep that file up to date when you change a model.

Done (shared tables): User, OtpCode, Household, Area, Assembly.
The other model files are TODO stubs: whoever builds that story fills in its model."""

from app.models.area import Area, Assembly
from app.models.enums import Role
from app.models.household import Household
from app.models.otp_code import OtpCode
from app.models.user import User

__all__ = ["Area", "Assembly", "Household", "OtpCode", "Role", "User"]
