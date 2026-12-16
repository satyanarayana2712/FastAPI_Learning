from enum import Enum
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

app = FastAPI(
    title="Advanced Registration API",
    description="Experiment 5: Custom field and model validators",
    version="1.0.0",
)

registrations = []

class AccountType(str, Enum):
    student = "student"
    professional = "professional"
    researcher = "researcher"

class RegistrationForm(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=50,
        description="Letters and spaces only",
    )
    email: EmailStr = Field(description="Valid email address")
    phone: str = Field(
        pattern=r"^[6-9]\d{9}$",
        description="10-digit Indian mobile number starting with 6-9",
    )
    password: str = Field(
        min_length=8,
        max_length=64,
        description="At least 8 characters with upper, lower, digit and symbol",
    )
    confirm_password: str
    age: int = Field(ge=16, le=100)
    account_type: AccountType = AccountType.student
    accepted_terms: bool

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        cleaned = " ".join(value.split())
        if not all(part.isalpha() for part in cleaned.split()):
            raise ValueError("Name may contain only letters and spaces")
        if len(cleaned.split()) < 2:
            raise ValueError("Please enter both first and last name")
        return cleaned.title()

    @field_validator("email")
    @classmethod
    def validate_email_domain(cls, value: EmailStr) -> str:
        allowed_domains = {"gmail.com", "outlook.com", "example.com"}
        email = str(value).lower()
        domain = email.split("@")[1]

        if domain not in allowed_domains:
            raise ValueError(
                f"Email domain must be one of: {', '.join(sorted(allowed_domains))}"
            )

        return email

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain at least one uppercase letter")

        if not any(char.islower() for char in value):
            raise ValueError("Password must contain at least one lowercase letter")

        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain at least one digit")

        if not any(char in "!@#$%^&*" for char in value):
            raise ValueError("Password must contain at least one symbol: !@#$%^&*")

        return value

    @model_validator(mode="after")
    def validate_passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Password and confirm password do not match")
        return self

    @model_validator(mode="after")
    def validate_terms(self):
        if not self.accepted_terms:
            raise ValueError("You must accept the terms and conditions")
        return self

@app.get("/")
def root():
    return {"message": "Advanced Registration API is running"}

@app.get("/registrations")
def list_registrations():
    return registrations

@app.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(form: RegistrationForm):
    for existing in registrations:
        if existing["email"] == str(form.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This email is already registered",
            )

    record = {
        "id": len(registrations) + 1,
        **form.model_dump(exclude={"password", "confirm_password"}),
    }
    registrations.append(record)
    return record
