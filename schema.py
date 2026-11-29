from typing import Literal

from pydantic import BaseModel, ConfigDict


class Extracted(BaseModel):
    # Reject extra fields and values with the wrong type.
    model_config = ConfigDict(extra="forbid", strict=True)

    # Use None when the job post leaves out a detail.
    title: str | None
    company: str | None
    city: str | None

    # Store the monthly salary as a whole number, such as 50000.
    monthly_salary_pkr: int | None

    # If the work mode is known, it must be one of these three values.
    work_mode: Literal["remote", "hybrid", "onsite"] | None