import hashlib
import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("user-api")

app = FastAPI(
    title="User Directory API",
    description="Experiment 7: Custom exceptions and global handlers",
    version="1.0.0",
)

# ---------- Error response models ----------


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list | dict | None = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


# ---------- Domain exceptions ----------


class AppError(Exception):
    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: list | dict | None = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details
        super().__init__(message)


class NotFoundError(AppError):
    def __init__(self, message: str, code: str = "NOT_FOUND", details=None):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_404_NOT_FOUND,
            details=details,
        )


class ConflictError(AppError):
    def __init__(self, message: str, code: str = "CONFLICT", details=None):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_409_CONFLICT,
            details=details,
        )


# ---------- Global handlers ----------


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    logger.warning(
        "Application error | path=%s | code=%s | message=%s",
        request.url.path,
        exc.code,
        exc.message,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    logger.info(
        "Validation error | path=%s | errors=%s",
        request.url.path,
        exc.errors(),
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": exc.errors(),
            },
        },
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled error | path=%s",
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Something went wrong. Please try again later.",
                "details": None,
            },
        },
    )


# ---------- Models ----------


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    age: int = Field(ge=16, le=100)


class UserPublic(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int


class UserInDB(UserPublic):
    hashed_password: str


users: list[UserInDB] = []


def hash_password(password: str) -> str:
    # Demonstration only. Use bcrypt or Argon2 in production.
    return hashlib.sha256(password.encode()).hexdigest()


# ---------- Routes ----------


@app.get("/")
def root():
    return {"message": "User Directory API is running"}


@app.post(
    "/users",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"model": ErrorResponse, "description": "Duplicate email"},
        422: {"model": ErrorResponse, "description": "Validation failed"},
    },
)
def create_user(user: UserCreate):
    for existing in users:
        if existing.email.lower() == str(user.email).lower():
            raise ConflictError(
                message="A user with this email already exists",
                code="EMAIL_ALREADY_EXISTS",
            )

    record = UserInDB(
        id=len(users) + 1,
        name=user.name.strip().title(),
        email=str(user.email).lower(),
        age=user.age,
        hashed_password=hash_password(user.password),
    )
    users.append(record)
    return record


@app.get("/users", response_model=list[UserPublic])
def list_users():
    return users


@app.get(
    "/users/{user_id}",
    response_model=UserPublic,
    responses={
        404: {"model": ErrorResponse, "description": "User not found"},
    },
)
def get_user(user_id: int):
    for user in users:
        if user.id == user_id:
            return user

    raise NotFoundError(
        message=f"User with id {user_id} not found",
        code="USER_NOT_FOUND",
    )


@app.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": "User not found"},
    },
)
def delete_user(user_id: int):
    for index, user in enumerate(users):
        if user.id == user_id:
            users.pop(index)
            return

    raise NotFoundError(
        message=f"User with id {user_id} not found",
        code="USER_NOT_FOUND",
    )


@app.get("/debug/crash")
def debug_crash():
    raise RuntimeError("Intentional crash for testing the 500 handler")