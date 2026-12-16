import hashlib
from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="User Directory API",
    description="Experiment 6: Response models and status codes",
    version="1.0.0",
)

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

@app.get("/")
def root():
    return {"message": "User Directory API is running"}

@app.post(
    "/users",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_user(user: UserCreate):
    for existing in users:
        if existing.email.lower() == str(user.email).lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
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

@app.get("/users/{user_id}", response_model=UserPublic)
def get_user(user_id: int):
    for user in users:
        if user.id == user_id:
            return user

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"User with id {user_id} not found",
    )

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int):
    for index, user in enumerate(users):
        if user.id == user_id:
            users.pop(index)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"User with id {user_id} not found",
    )
