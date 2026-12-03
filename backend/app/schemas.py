from typing import Annotated

from pydantic import AwareDatetime as PydAwareDatetime
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
# PostgreSQL INTEGER is a signed 32-bit value; phone numbers must be non-negative.
PhoneInt = Annotated[int, Field(strict=True, ge=0, le=2147483647)]


class RecordBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Text
    phone: PhoneInt
    business: Text
    meeting_date: PydAwareDatetime


class RecordCreate(RecordBase):
    pass


class RecordUpdate(RecordBase):
    """Full replacement: all required fields must be provided."""


class RecordRead(RecordBase):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    id: int
