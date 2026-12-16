# FastAPI Experiments Lab Manual (Experiments 1–6)

> **Current Progress**: Experiments 1–6 completed ✅
> **Source**: Extracted and reformatted from `experiments document.docx`
> **Repository**: Each experiment is in its own folder (`Experiment-1/` through `Experiment-6/`) with a `main.py` file.

---

## 📚 Unit I: FastAPI Foundations

### Experiment 1: Environment Setup and First Application

**Aim**: Install FastAPI and Uvicorn, create a virtual environment, and run a minimal web application with a health-check endpoint.

**Concepts**: Virtual environments, pip, project structure, ASGI, Uvicorn, route decorators, JSON responses.

**Repository Location**: `Experiment-1/main.py`

#### Requirements

- Python 3.10 or newer
- Code editor (VS Code recommended)
- Terminal or Command Prompt
- Internet connection for package installation

#### Step-by-Step Instructions

**Step 1: Verify Python**

```bash
python --version
# On macOS/Linux: python3 --version
```

You should see Python 3.10 or higher.

**Step 2: Create the project folder**

```bash
mkdir fastapi-lab
cd fastapi-lab
```

**Step 3: Create a virtual environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

After activation, your terminal prompt should begin with `(venv)`.

**Step 4: Install FastAPI and Uvicorn**

```bash
pip install fastapi uvicorn
pip list  # Verify installation
```

**Step 5: Create the application** (`Experiment-1/main.py`)

```python
from fastapi import FastAPI

app = FastAPI(
    title="Minimal FastAPI App",
    description="Experiment 1: A minimal API for the FastAPI Lab",
    version="1.0.0",
)

@app.get("/")
def read_root():
    return {"message": "Welcome to FastAPI"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
```

**What each line does**:

- `FastAPI()` creates the application object
- `title`, `description`, `version` appear in generated documentation
- `@app.get("/")` registers a function for HTTP GET requests to the root URL
- Returned dictionaries are automatically converted to JSON
- `@app.get("/health")` creates a health-check endpoint

**Step 6: Run the server**

```bash
uvicorn main:app --reload
```

- `main` = filename `main.py`
- `app` = FastAPI object inside that file
- `--reload` = restarts server automatically on code changes

**Step 7: Test the endpoints**

- Browser: `http://127.0.0.1:8000/` → Welcome message
- Browser: `http://127.0.0.1:8000/health` → `{"status":"ok"}`
- Terminal: `curl http://127.0.0.1:8000/`

**Step 8: Explore automatic documentation**
Open `http://127.0.0.1:8000/docs` — Swagger UI generated automatically from type hints.

#### Observation Checklist

- [ ] Server started on port 8000
- [ ] GET `/` returned HTTP 200 with welcome message
- [ ] GET `/health` returned HTTP 200 with `{"status":"ok"}`
- [ ] `/docs` displayed both endpoints
- [ ] Code changes triggered auto-reload

#### Viva Questions

1. What is the difference between FastAPI and Uvicorn?
2. Why do we use a virtual environment?
3. What does `@app.get("/")` do?
4. How does FastAPI convert a Python dictionary into JSON?
5. What is the purpose of the `/health` endpoint?
6. Where does the OpenAPI documentation come from?

---

### Experiment 2: Routing and HTTP Methods

**Aim**: Implement a complete in-memory CRUD API using GET, POST, PUT, PATCH, DELETE. Understand status codes, route ordering, and error handling.

**Concepts**: HTTP methods, route ordering, status codes, `HTTPException`, in-memory storage.

**Repository Location**: `Experiment-2/main.py`

#### Folder Structure

```
fastApi/
├── venv/
├── requirements.txt
├── Experiment-1/
│   └── main.py
└── Experiment-2/
    └── main.py
```

#### Step 1: Activate virtual environment

```bash
cd C:\path\to\fastApi
venv\Scripts\activate
cd Experiment-2
```

#### Step 2: Application Code (`Experiment-2/main.py`)

```python
from fastapi import FastAPI, HTTPException, status

app = FastAPI(
    title="Task Manager API",
    description="Experiment 2: Routing and HTTP Methods",
    version="1.0.0",
)

tasks = [
    {"id": 1, "title": "Learn FastAPI routing", "completed": False},
    {"id": 2, "title": "Build a CRUD API", "completed": False},
]

# GET all tasks
@app.get("/tasks")
def get_tasks():
    return tasks

# GET completed tasks — MUST come before /tasks/{task_id}
@app.get("/tasks/completed")
def get_completed_tasks():
    return [task for task in tasks if task["completed"]]

# GET one task by ID
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task with id {task_id} not found",
    )

# POST a new task
@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(task: dict):
    if "title" not in task or not task["title"].strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title is required",
        )
    new_id = max((t["id"] for t in tasks), default=0) + 1
    new_task = {
        "id": new_id,
        "title": task["title"].strip(),
        "completed": task.get("completed", False),
    }
    tasks.append(new_task)
    return new_task

# PUT replaces entire task
@app.put("/tasks/{task_id}")
def replace_task(task_id: int, task: dict):
    for index, existing in enumerate(tasks):
        if existing["id"] == task_id:
            if "title" not in task or not task["title"].strip():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Title is required for full replacement",
                )
            updated = {
                "id": task_id,
                "title": task["title"].strip(),
                "completed": task.get("completed", False),
            }
            tasks[index] = updated
            return updated
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task with id {task_id} not found",
    )

# PATCH updates only supplied fields
@app.patch("/tasks/{task_id}")
def update_task(task_id: int, updates: dict):
    for task in tasks:
        if task["id"] == task_id:
            if "title" in updates:
                if not updates["title"].strip():
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Title cannot be empty",
                    )
                task["title"] = updates["title"].strip()
            if "completed" in updates:
                task["completed"] = bool(updates["completed"])
            return task
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task with id {task_id} not found",
    )

# DELETE a task
@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks.pop(index)
            return
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task with id {task_id} not found",
    )

@app.get("/health")
def health_check():
    return {"status": "ok", "total_tasks": len(tasks)}
```

#### Key Concepts Explained

**Route Ordering**

```python
# This MUST come before /tasks/{task_id}
@app.get("/tasks/completed")
```

If the dynamic route comes first, FastAPI tries to convert `"completed"` into an integer `task_id` and returns a 422 validation error.

**Status Codes Used**

| Code | Meaning              | Used For                          |
| ---- | -------------------- | --------------------------------- |
| 200  | OK                   | Successful GET, PUT, PATCH        |
| 201  | Created              | Successful POST                   |
| 204  | No Content           | Successful DELETE                 |
| 400  | Bad Request          | Missing or empty title            |
| 404  | Not Found            | Task ID does not exist            |
| 422  | Unprocessable Entity | Wrong type (e.g., `/tasks/abc`) |

**PUT vs PATCH**

- **PUT** replaces the whole resource. Omitted fields reset to defaults.
- **PATCH** changes only the fields you send. Unsent fields remain unchanged.

#### Step 3: Run the server

```bash
uvicorn main:app --reload
# Or if port 8000 is busy:
uvicorn main:app --reload --port 8001
```

Open `http://127.0.0.1:8000/docs` (or 8001).

#### Step 4: Test Sequence

1. `GET /tasks` — returns two seed tasks
2. `GET /tasks/1` — returns first task
3. `GET /tasks/99` — returns 404
4. `GET /tasks/abc` — returns 422
5. `POST /tasks` with `{"title": "Practice PATCH", "completed": false}` → 201, new task id: 3
6. `PUT /tasks/3` with full replacement object
7. `PATCH /tasks/3` with `{"completed": true}`
8. `DELETE /tasks/3` — returns 204 No Content
9. `GET /tasks/3` — now returns 404
10. `GET /tasks/completed` — returns only completed tasks

#### Observation Checklist

- [ ] GET `/tasks` returned both seed tasks (200)
- [ ] POST `/tasks` created task with new ID (201)
- [ ] PUT replaced full task, reset omitted fields
- [ ] PATCH changed only supplied field
- [ ] DELETE returned 204, task disappeared
- [ ] Missing ID returned 404
- [ ] Non-integer ID returned 422
- [ ] `/tasks/completed` worked due to correct route ordering

#### Viva Questions

1. What is the difference between PUT and PATCH?
2. Why does `/tasks/completed` need to be declared before `/tasks/{task_id}`?
3. What does status code 201 indicate?
4. When should an API return 204?
5. What causes a 422 response in FastAPI?
6. Why does the task list reset when the server restarts?
7. What is the difference between a path parameter and a query parameter?

---

### Experiment 3: Path and Query Parameters

**Aim**: Pass dynamic values through URL paths and optional filters through query strings.

**Concepts**: Path parameters, type conversion, query parameters, default values, `Query()` validation.

**Repository Location**: `Experiment-3/main.py`

#### Application Code (`Experiment-3/main.py`)

```python
from fastapi import FastAPI, HTTPException, Path, Query

app = FastAPI(
    title="Product Catalog API",
    description="Experiment 3: Path and query parameters",
    version="1.0.0",
)

items = [
    {"id": 1, "name": "Python Crash Course", "category": "books", "price": 499.0, "in_stock": True},
    {"id": 2, "name": "FastAPI Guide", "category": "books", "price": 799.0, "in_stock": True},
    {"id": 3, "name": "Mechanical Keyboard", "category": "electronics", "price": 2499.0, "in_stock": False},
    {"id": 4, "name": "USB-C Hub", "category": "electronics", "price": 1499.0, "in_stock": True},
    {"id": 5, "name": "Notebook", "category": "stationery", "price": 99.0, "in_stock": True},
]

@app.get("/")
def root():
    return {"message": "Product catalog API is running"}

# Static route before dynamic /items/{item_id}
@app.get("/items/summary")
def items_summary():
    categories = sorted({item["category"] for item in items})
    return {
        "total_items": len(items),
        "categories": categories,
        "in_stock": sum(1 for item in items if item["in_stock"]),
    }

@app.get("/items")
def list_items(
    category: str | None = Query(
        default=None,
        description="Filter by category (e.g., books or electronics)",
    ),
    limit: int = Query(
        default=4,
        ge=1,
        le=100,
        description="Maximum number of items to return",
    ),
    max_price: float | None = Query(
        default=None,
        ge=0,
        description="Return items priced at or below this value",
    ),
    in_stock: bool | None = Query(
        default=None,
        description="Filter by stock availability",
    ),
):
    results = items
    if category is not None:
        results = [item for item in results if item["category"].lower() == category.lower()]
    if max_price is not None:
        results = [item for item in results if item["price"] <= max_price]
    if in_stock is not None:
        results = [item for item in results if item["in_stock"] == in_stock]
    return results[:limit]

@app.get("/items/{item_id}")
def get_item(
    item_id: int = Path(
        ...,
        gt=0,
        description="Positive integer ID of the item",
    )
):
    for item in items:
        if item["id"] == item_id:
            return item
    raise HTTPException(
        status_code=404,
        detail=f"Item with id {item_id} not found",
    )
```

#### Key Concepts

**Path Parameters** (`Path(...)`)

- Part of the URL path: `/items/{item_id}`
- Type conversion automatic (string → int)
- Validation: `gt=0` ensures positive integers
- Required by default (`...`)

**Query Parameters** (`Query(...)`)

- After `?` in URL: `/items?category=books&limit=10`
- Optional with defaults
- Validation: `ge=1, le=100` for bounds checking
- Automatic 422 for invalid types

**Static vs Dynamic Routing**

```python
@app.get("/items/summary")   # Static — declared FIRST
@app.get("/items/{item_id}") # Dynamic — declared SECOND
```

#### Test Cases

| Request                                     | Expected                 |
| ------------------------------------------- | ------------------------ |
| `GET /items`                              | All items (limited to 4) |
| `GET /items?category=books`               | Books only               |
| `GET /items?max_price=500`                | Items ≤ ₹500           |
| `GET /items?in_stock=true`                | In-stock items           |
| `GET /items?category=electronics&limit=2` | 2 electronics items      |
| `GET /items/1`                            | Single item              |
| `GET /items/99`                           | 404                      |
| `GET /items/abc`                          | 422                      |
| `GET /items?limit=0`                      | 422 (validation)         |
| `GET /items?max_price=-1`                 | 422 (validation)         |

#### Viva Questions

1. What is the difference between path and query parameters?
2. How does FastAPI convert path parameters to the declared type?
3. What happens if you declare a dynamic route before a static one?
4. What does `Query(..., ge=1, le=100)` enforce?
5. How do you make a query parameter required?
6. What does `Path(..., gt=0)` do?

---

### Experiment 4: Request Bodies with Pydantic

**Aim**: Accept and validate structured JSON request bodies using Pydantic models.

**Concepts**: `BaseModel`, fields, type hints, nested models, `Field()` constraints, automatic 422 validation errors.

**Repository Location**: `Experiment-4/main.py`

#### Application Code (`Experiment-4/main.py`)

```python
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="Student Registration API",
    description="Experiment 4: Request bodies with Pydantic",
    version="1.0.0",
)

students = []

class Address(BaseModel):
    city: str = Field(
        min_length=2,
        max_length=50,
        description="City of residence",
    )
    state: str = Field(
        min_length=2,
        max_length=50,
        description="State of residence",
    )
    pincode: str = Field(
        pattern=r"^\d{6}$",
        description="Six-digit Indian PIN code",
    )

class StudentCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=50,
        description="Full name of the student",
    )
    email: EmailStr = Field(
        description="Valid email address",
    )
    age: int = Field(
        ge=16,
        le=60,
        description="Age must be between 16 and 60",
    )
    subjects: list[str] = Field(
        min_length=1,
        max_length=6,
        description="Between 1 and 6 subjects",
    )
    address: Address

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Ananya Rao",
                "email": "ananya@example.com",
                "age": 20,
                "subjects": ["Python", "FastAPI", "Databases"],
                "address": {
                    "city": "Vijayawada",
                    "state": "Andhra Pradesh",
                    "pincode": "520001",
                },
            }
        }
    }

@app.get("/")
def root():
    return {"message": "Student Registration API is running"}

@app.get("/students")
def list_students():
    return students

@app.post("/students", status_code=status.HTTP_201_CREATED)
def register_student(student: StudentCreate):
    for existing in students:
        if existing["email"].lower() == student.email.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this email already exists",
            )
    new_student = {
        "id": len(students) + 1,
        **student.model_dump(),
    }
    students.append(new_student)
    return new_student
```

#### What Pydantic Validates Automatically

| Field               | Constraint                      | Error If             |
| ------------------- | ------------------------------- | -------------------- |
| `name`            | `min_length=2, max_length=50` | < 2 or > 50 chars    |
| `email`           | `EmailStr`                    | Malformed email      |
| `age`             | `ge=16, le=60`                | < 16 or > 60         |
| `subjects`        | `min_length=1, max_length=6`  | Empty or > 6 items   |
| `address.city`    | `min_length=2, max_length=50` | Invalid city         |
| `address.state`   | `min_length=2, max_length=50` | Invalid state        |
| `address.pincode` | `pattern=r"^\d{6}$"`          | Not exactly 6 digits |

#### Key Features

**Nested Models**

```python
address: Address  # Requires nested object in request
```

**Automatic Documentation**
The `model_config` with `json_schema_extra` provides example requests in `/docs`.

**model_dump()**

```python
student.model_dump()  # Converts Pydantic model → plain dict for storage
```

#### Test Cases

**Valid Request**:

```json
{
  "name": "Ananya Rao",
  "email": "ananya@example.com",
  "age": 20,
  "subjects": ["Python", "FastAPI", "Databases"],
  "address": {
    "city": "Vijayawada",
    "state": "Andhra Pradesh",
    "pincode": "520001"
  }
}
```

Expected: 201 Created with `id` field added.

**Invalid Requests** (all return 422):

- Missing fields
- Age 15 or 61
- Invalid email format
- Empty subjects list
- Pincode "12345" or "ABC123"
- Duplicate email → 409 Conflict

#### Viva Questions

1. What is the difference between a Pydantic model and a Python dictionary?
2. Why does FastAPI return 422 instead of 400 for validation errors?
3. What does `Field(ge=16, le=60)` enforce?
4. How does `EmailStr` validate an address?
5. What is a nested Pydantic model?
6. What is the purpose of `model_dump()`?
7. Why is 409 Conflict appropriate for a duplicate email?
8. Where does the example request in `/docs` come from?

---

### Experiment 5: Advanced Validation and Custom Validators

**Aim**: Implement field-level and model-level validation using Pydantic validators, including custom rules for names, email domains, password strength, phone numbers, and cross-field checks.

**Concepts**: `@field_validator`, `@model_validator(mode="after")`, regex patterns, `EmailStr`, `Enum`, cross-field rules, raising `ValueError` for 422 responses, excluding sensitive fields.

**Repository Location**: `Experiment-5/main.py`

#### Application Code (`Experiment-5/main.py`)

```python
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

    # Field validators — single field rules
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

    # Model validators — cross-field rules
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
```

#### Validator Types

| Validator       | Decorator                          | Use Case                                      |
| --------------- | ---------------------------------- | --------------------------------------------- |
| Field Validator | `@field_validator("field_name")` | Single-field rules (format, domain, strength) |
| Model Validator | `@model_validator(mode="after")` | Cross-field rules (password match, terms)     |

**Key Points**:

- `@field_validator` runs after basic type/length checks
- `@model_validator(mode="after")` runs after all fields validated — `self` gives access to all fields
- Raising `ValueError` → automatic 422 response with your message
- `exclude={"password", "confirm_password"}` prevents sensitive data in response

#### Validation Rules Summary

| Field                | Rules                                                          |
| -------------------- | -------------------------------------------------------------- |
| `full_name`        | Letters + spaces only, min 2 words, auto-title-cased           |
| `email`            | Valid format + domain in {gmail.com, outlook.com, example.com} |
| `phone`            | Regex `^[6-9]\d{9}$` — 10 digits, starts 6-9                |
| `password`         | 8-64 chars, requires upper + lower + digit + symbol            |
| `confirm_password` | Must match `password` (model validator)                      |
| `accepted_terms`   | Must be `true` (model validator)                             |
| `account_type`     | Enum: student/professional/researcher                          |

#### Viva Questions

1. What is the difference between `field_validator` and `model_validator`?
2. Why is `mode="after"` used in the password-match validator?
3. Why must the model validator return `self`?
4. How does raising `ValueError` become a 422 response?
5. What does `exclude={"password"}` do in `model_dump()`?
6. Why use `Enum` instead of a plain string for `account_type`?
7. What does the regex `^[6-9]\d{9}$` enforce?
8. Why is `EmailStr` alone not enough for a domain restriction?

---

### Experiment 6: Response Models and Status Codes

**Aim**: Define separate request and response models, prevent sensitive fields (passwords) from appearing in API responses, apply correct HTTP status codes, and return empty body for deleted resources.

**Concepts**: `response_model`, response filtering, separate input/public/internal models, hiding sensitive fields at schema level, `status_code=201`, `204 No Content`, `409 Conflict`, `404 Not Found`, automatic response documentation.

**Repository Location**: `Experiment-6/main.py`

#### Application Code (`Experiment-6/main.py`)

```python
import hashlib
from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="User Directory API",
    description="Experiment 6: Response models and status codes",
    version="1.0.0",
)

# Request model — what client SENDS
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    age: int = Field(ge=16, le=100)

# Response model — what client RECEIVES (no password)
class UserPublic(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int

# Internal model — what we STORE (includes hash)
class UserInDB(UserPublic):
    hashed_password: str

users: list[UserInDB] = []

def hash_password(password: str) -> str:
    # Demo only. Use bcrypt or Argon2 in production.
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
    return record  # FastAPI filters to UserPublic automatically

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
```

#### Three-Model Pattern

| Model          | Purpose          | Contains                                      |
| -------------- | ---------------- | --------------------------------------------- |
| `UserCreate` | Request input    | name, email, **password**, age          |
| `UserPublic` | Response output  | id, name, email, age                          |
| `UserInDB`   | Internal storage | All public fields + **hashed_password** |

**Why separate?**

- Public contract ≠ internal representation
- `response_model=UserPublic` filters automatically — even if you return `UserInDB`, only public fields are serialized
- Safer than manual field deletion

#### Status Codes Used

| Code | Meaning              | Endpoint                            |
| ---- | -------------------- | ----------------------------------- |
| 200  | OK                   | GET `/users`, GET `/users/{id}` |
| 201  | Created              | POST `/users`                     |
| 204  | No Content           | DELETE `/users/{id}`              |
| 404  | Not Found            | GET/DELETE missing user             |
| 409  | Conflict             | Duplicate email on POST             |
| 422  | Unprocessable Entity | Invalid request body                |

**Why `Response` for 204?**
A 204 response must have **no body**. Returning `None` can still produce empty JSON. `Response(status_code=204)` guarantees truly empty response.

#### Test Cases

```bash
# Create user
curl -X POST http://127.0.0.1:8005/users \
  -H "Content-Type: application/json" \
  -d '{"name":"ananya rao","email":"ananya@example.com","password":"Strong@123","age":20}'
# → 201, response has NO password field

# Get all
curl http://127.0.0.1:8005/users
# → List of public objects only

# Get one
curl http://127.0.0.1:8005/users/1
# → Single public object

# Duplicate email
curl -X POST ... (same email)
# → 409 Conflict

# Delete
curl -i -X DELETE http://127.0.0.1:8005/users/1
# → 204 No Content, NO body (check with -i)

# Invalid input
curl -X POST ... -d '{"age":15}'
# → 422
```

#### Observation Checklist

- [ ] POST `/users` returned 201 with no password field
- [ ] GET `/users` returned public objects only
- [ ] GET `/users/1` returned correct user
- [ ] GET `/users/99` returned 404
- [ ] Duplicate email returned 409
- [ ] DELETE `/users/1` returned 204 with empty body
- [ ] GET `/users/1` after deletion returned 404
- [ ] Invalid age/password returned 422
- [ ] `/docs` showed `UserPublic` as response schema

#### Viva Questions

1. What is the difference between `UserCreate`, `UserPublic`, and `UserInDB`?
2. How does `response_model` prevent a password from leaking?
3. Why is returning `UserInDB` from the function still safe?
4. When should an API return 201 instead of 200?
5. Why must a 204 response have no body?
6. What is the difference between 404 and 409?
7. Why is hashing with SHA-256 only a demonstration and not production-ready?
8. How does `/docs` know the response schema?

---

### Experiment 7: Exception Handling and Global Error Handlers

**Aim**: Replace scattered `HTTPException` calls with custom application exceptions and global exception handlers, so every error — validation failure, missing record, duplicate email, or unexpected crash — returns the same JSON structure.

**Concepts**: Custom exception classes, `@app.exception_handler()` for global handling, `RequestValidationError`, unhandled exceptions, consistent error response schema, logging without leaking internals, documenting error responses in `/docs`.

**Repository Location**: `Experiment-7/main.py`

#### Application Code (`Experiment-7/main.py`)

```python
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
```

#### Error Hierarchy

```
Exception
└── AppError
    ├── NotFoundError
    └── ConflictError
```

`AppError` holds shared fields: message, error code, HTTP status, and optional details.
Subclasses (`NotFoundError`, `ConflictError`) set the status code automatically.

#### How the Handlers Work

| Handler | Catches | Returns |
|---------|---------|---------|
| `app_error_handler` | `AppError` + subclasses | Standard envelope with code, message, details |
| `validation_error_handler` | `RequestValidationError` | Wrapped 422 in same envelope |
| `unhandled_error_handler` | `Exception` (catch-all) | Generic 500, logs full traceback |

**Why this hierarchy?**  
One handler for the parent class (`AppError`) catches all subclasses. Routes simply raise meaningful exceptions:

```python
raise NotFoundError(message=f"User with id {user_id} not found", code="USER_NOT_FOUND")
raise ConflictError(message="A user with this email already exists", code="EMAIL_ALREADY_EXISTS")
```

#### Consistent Error Envelope

Every error now has the same structure:

```json
{
  "success": false,
  "error": {
    "code": "MACHINE_READABLE_CODE",
    "message": "Human-readable explanation",
    "details": null
  }
}
```

- `success` tells the client whether the request succeeded
- `code` is stable and safe for frontend logic
- `message` is for humans
- `details` holds validation errors or extra context

#### Test Cases

| Request | Expected |
|---------|----------|
| `POST /users` (valid) | 201 Created |
| `GET /users/99` | 404 with `USER_NOT_FOUND` |
| `POST /users` (duplicate email) | 409 with `EMAIL_ALREADY_EXISTS` |
| `POST /users` (invalid fields) | 422 with `VALIDATION_ERROR` + field details |
| `GET /debug/crash` | 500 with `INTERNAL_SERVER_ERROR`, generic message |
| `DELETE /users/99` | 404 with `USER_NOT_FOUND` |

#### Viva Questions

1. Why is a custom exception hierarchy better than repeating `HTTPException` everywhere?
2. How does one handler catch `NotFoundError` and `ConflictError` together?
3. What is the difference between `HTTPException` and a custom `AppError`?
4. Why should the 500 handler hide the original exception message?
5. What does `logger.exception()` record that `logger.error()` does not?
6. Why normalize FastAPI's default 422 response?
7. What is the purpose of a stable machine-readable error code?
8. Why should error responses not include stack traces?

---

## 🛠️ Running Any Experiment

```bash
# 1. Navigate to experiment folder
cd Experiment-1  # or 2, 3, 4, 5, 6

# 2. Activate virtual environment (from repo root)
..\venv\Scripts\activate  # Windows
# source ../venv/bin/activate  # macOS/Linux

# 3. Run with uvicorn
uvicorn main:app --reload

# 4. Open docs
# http://127.0.0.1:8000/docs
```

**Port Conflicts**: If port 8000 is busy, use:

```bash
uvicorn main:app --reload --port 8001
# Then use http://127.0.0.1:8001/docs
```

---

## 📁 Repository Structure

```
FastApi/
├── .gitignore
├── README.md
├── EXPERIMENTS_GUIDE.md    ← This file
├── requirements.txt
├── Experiment-1/
│   └── main.py
├── Experiment-2/
│   └── main.py
├── Experiment-3/
│   └── main.py
├── Experiment-4/
│   └── main.py
├── Experiment-5/
│   └── main.py
├── Experiment-6/
│   └── main.py
├── Experiment-7/
│   └── main.py
└── venv/                   ← Ignored by .gitignore
```

---

## 🎯 Next Steps (Experiments 8–20)

The original lab manual continues with:

- **Unit II**: Dependency Injection, Async Endpoints (Experiment 7 ✅ done)
- **Unit III**: Database CRUD, File Upload, Background Tasks
- **Unit IV**: Streaming, Middleware/CORS, JWT Auth, Testing, Docker
- **Unit V**: LLM Chat Endpoint, RAG & Agent Tool Endpoints

These are documented in the source `experiments document.docx` but not yet implemented in this repository.

---

### Experiment 8: Dependency Injection with `Depends()`

**Aim**: Implement reusable dependency injection using FastAPI's `Depends()` for database sessions (yield-based setup/teardown), pagination parameters, and filter logic — enabling clean separation of concerns and testable route handlers.

**Concepts**: `Depends()`, yield dependencies (generator pattern), sub-dependencies (dependency chains), `Annotated` for type hints, class-based dependencies, dependency overrides for testing, `Query()` validation inside dependencies.

**Repository Location**: `Experiment-8/main.py`

#### Application Code (`Experiment-8/main.py`)

```python
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Annotated, Generator

from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="Dependency Injection Demo",
    description="Experiment 8: get_db() and pagination dependencies",
    version="1.0.0",
)

# =============================================================================
# SIMULATED DATABASE LAYER
# =============================================================================

@dataclass
class DatabaseSession:
    """Simulates a DB connection/session."""
    is_open: bool = False
    query_log: list[str] = None

    def __post_init__(self):
        self.query_log = []

    def open(self):
        self.is_open = True
        self.query_log.append("-- OPENED CONNECTION --")

    def close(self):
        self.is_open = False
        self.query_log.append("-- CLOSED CONNECTION --")

    def execute(self, query: str):
        if not self.is_open:
            raise RuntimeError("Session not open")
        self.query_log.append(query)
        return f"Result for: {query}"


# In-memory "database" for demo
FAKE_USERS_DB = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"},
    {"id": 3, "name": "Carol", "email": "carol@example.com"},
    {"id": 4, "name": "Dave", "email": "dave@example.com"},
    {"id": 5, "name": "Eve", "email": "eve@example.com"},
    {"id": 6, "name": "Frank", "email": "frank@example.com"},
    {"id": 7, "name": "Grace", "email": "grace@example.com"},
    {"id": 8, "name": "Heidi", "email": "heidi@example.com"},
    {"id": 9, "name": "Ivan", "email": "ivan@example.com"},
    {"id": 10, "name": "Judy", "email": "judy@example.com"},
]


# =============================================================================
# DEPENDENCY: get_db() — yield-based (setup + teardown)
# =============================================================================

def get_db() -> Generator[DatabaseSession, None, None]:
    """
    FastAPI dependency that provides a database session.

    Yield-based dependencies:
    - Code BEFORE yield = setup (runs before route)
    - Code AFTER yield = teardown (runs after route, even on exception)
    - The yielded value is injected into the route parameter
    """
    db = DatabaseSession()
    db.open()
    try:
        yield db  # Route receives this DatabaseSession instance
    finally:
        db.close()  # Always runs — cleanup guaranteed


# Type alias for cleaner route signatures
DbSession = Annotated[DatabaseSession, Depends(get_db)]


# =============================================================================
# DEPENDENCY: pagination — reusable query params
# =============================================================================

@dataclass
class PaginationParams:
    """Encapsulates pagination logic."""
    page: int = 1
    size: int = 10

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


def pagination(
    page: Annotated[int, Query(ge=1, description="Page number (1-indexed)")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 10,
) -> PaginationParams:
    """
    Dependency that extracts and validates pagination params.

    Returns a PaginationParams object with computed offset/limit.
    Multiple routes can reuse this — no duplicated Query() declarations.
    """
    return PaginationParams(page=page, size=size)


Pagination = Annotated[PaginationParams, Depends(pagination)]


# =============================================================================
# DEPENDENCY: common query params (filter + sort)
# =============================================================================

@dataclass
class FilterParams:
    """Common query filters for list endpoints."""
    search: str | None = None
    sort_by: str = "id"
    sort_order: str = "asc"

    def apply(self, items: list[dict]) -> list[dict]:
        """Apply filters and sorting to a list of dicts."""
        result = items

        if self.search:
            search_lower = self.search.lower()
            result = [
                item for item in result
                if search_lower in item["name"].lower()
                or search_lower in item["email"].lower()
            ]

        reverse = self.sort_order == "desc"
        result.sort(key=lambda x: x.get(self.sort_by, ""), reverse=reverse)

        return result


def filters(
    search: Annotated[str | None, Query(description="Search name or email")] = None,
    sort_by: Annotated[str, Query(description="Field to sort by")] = "id",
    sort_order: Annotated[str, Query(pattern="^(asc|desc)$")] = "asc",
) -> FilterParams:
    """Dependency for common filter/sort parameters."""
    return FilterParams(search=search, sort_by=sort_by, sort_order=sort_order)


Filters = Annotated[FilterParams, Depends(filters)]


# =============================================================================
# PYDANTIC MODELS
# =============================================================================

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: str = Field(pattern=r"^[^@]+@[^@]+\.[^@]+$")


class UserPublic(BaseModel):
    id: int
    name: str
    email: str


class PaginatedResponse(BaseModel):
    items: list[UserPublic]
    total: int
    page: int
    size: int
    pages: int


# =============================================================================
# ROUTES
# =============================================================================

@app.get("/")
def root():
    return {"message": "Dependency Injection Demo API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


# -----------------------------------------------------------------------------
# Route using get_db() — demonstrates session lifecycle
# -----------------------------------------------------------------------------

@app.get("/users/db-info")
def db_info(db: DbSession):
    """
    Shows that the same session is shared within one request.
    The dependency runs once per request, yields the session,
    and closes it after the response.
    """
    # Simulate a query
    db.execute("SELECT version()")
    return {
        "session_open": db.is_open,
        "queries_executed": len(db.query_log),
        "query_log": db.query_log,
    }


# -----------------------------------------------------------------------------
# Route using pagination + filters — reusable query logic
# -----------------------------------------------------------------------------

@app.get("/users", response_model=PaginatedResponse)
def list_users(
    pagination: Pagination,
    filters: Filters,
    db: DbSession,  # Also uses db to show multi-dependency injection
):
    """
    Combines multiple dependencies:
    - pagination: page, size → offset, limit
    - filters: search, sort_by, sort_order → filtered/sorted list
    - db: database session (logged for demo)
    """
    db.execute("SELECT * FROM users")

    # Apply filters
    filtered = filters.apply(FAKE_USERS_DB)
    total = len(filtered)

    # Apply pagination
    paginated = filtered[pagination.offset : pagination.offset + pagination.limit]

    return PaginatedResponse(
        items=[UserPublic(**u) for u in paginated],
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


# -----------------------------------------------------------------------------
# Route demonstrating dependency OVERRIDE (for testing)
# -----------------------------------------------------------------------------

# This is a "real" dependency that would hit an external service
async def get_external_api_key() -> str:
    """Simulates fetching an API key from a vault/config."""
    return "prod-secret-key-12345"


ExternalApiKey = Annotated[str, Depends(get_external_api_key)]


@app.get("/external-call")
def external_call(api_key: ExternalApiKey):
    """In production, this calls a real external API."""
    return {"message": "Called external API", "key_prefix": api_key[:8] + "..."}


# =============================================================================
# DEPENDENCY OVERRIDE DEMO (for testing)
# =============================================================================

# To test /external-call without real external calls:
# 1. Create a test override
# 2. Apply it to app.dependency_overrides
# 3. Run tests
# 4. Clear overrides

def override_get_external_api_key() -> str:
    """Test double — returns a fake key."""
    return "test-key-override"


# Uncomment to enable override for manual testing:
# app.dependency_overrides[get_external_api_key] = override_get_external_api_key


# =============================================================================
# CLASS-BASED DEPENDENCY (alternative pattern)
# =============================================================================

class PaginationClass:
    """Class-based dependency with __call__ method."""

    def __init__(
        self,
        page: Annotated[int, Query(ge=1)] = 1,
        size: Annotated[int, Query(ge=1, le=100)] = 10,
    ):
        self.page = page
        self.size = size

    def __call__(self) -> PaginationParams:
        return PaginationParams(page=self.page, size=self.size)


# Usage: PaginationClassDep = Annotated[PaginationParams, Depends(PaginationClass)]


# =============================================================================
# SUB-DEPENDENCY (dependency that depends on another dependency)
# =============================================================================

def get_current_user_id(db: DbSession) -> int:
    """
    A dependency that ITSELF depends on get_db().
    This creates a dependency chain: route → get_current_user_id → get_db
    """
    # In real app: decode JWT, look up user in DB, return user_id
    db.execute("SELECT user_id FROM sessions WHERE token = '...'")
    return 42  # Simulated authenticated user ID


CurrentUserId = Annotated[int, Depends(get_current_user_id)]


@app.get("/my-profile")
def my_profile(user_id: CurrentUserId, db: DbSession):
    """
    This route gets BOTH the user_id (from sub-dependency)
    and the db session (direct dependency).
    FastAPI resolves the entire dependency graph automatically.
    """
    db.execute(f"SELECT * FROM users WHERE id = {user_id}")
    return {"user_id": user_id, "message": "Profile data would go here"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

#### Dependency Injection Patterns

| Pattern | Use Case | Example |
|---------|----------|---------|
| **Yield-based** | Setup + teardown (DB, files, connections) | `get_db()` — opens, yields, closes |
| **Function dependency** | Reusable query params, computed values | `pagination()`, `filters()` |
| **Class-based** | Stateful or configurable deps | `PaginationClass` with `__call__` |
| **Sub-dependency** | Auth → DB chain, nested logic | `get_current_user_id` → `get_db` |
| **Dependency override** | Testing with mocks | `app.dependency_overrides[dep] = mock` |

#### Yield-Based Dependency Flow

```python
def get_db():
    db = DatabaseSession()
    db.open()           # ← SETUP (before route runs)
    try:
        yield db        # ← ROUTE RECEIVES THIS
    finally:
        db.close()      # ← TEARDOWN (always runs, even on error)
```

**Key guarantee**: The `finally` block executes after the route completes, whether it succeeds, raises an exception, or is cancelled.

#### Dependency Graph Resolution

FastAPI builds a directed acyclic graph (DAG) of dependencies:

```
list_users
    ├── pagination()     → PaginationParams
    ├── filters()        → FilterParams
    └── get_db()         → DatabaseSession
        └── (opens, yields, closes)

my_profile
    ├── get_current_user_id  → int
    │   └── get_db()         → DatabaseSession  (shared with above!)
    └── get_db()             → SAME instance (per-request singleton)
```

**Per-request singleton**: Within one request, `get_db()` runs **once** — all dependents share the same `DatabaseSession` instance.

#### Dependency Overrides for Testing

```python
# In test file
from main import app, get_external_api_key

def test_override():
    app.dependency_overrides[get_external_api_key] = lambda: "test-key"
    client = TestClient(app)
    response = client.get("/external-call")
    assert response.json()["key_prefix"] == "test-"
    app.dependency_overrides.clear()  # Clean up
```

This lets you test routes without real external services, databases, or secrets.

#### Test Cases

| Request | Expected |
|---------|----------|
| `GET /users/db-info` | 200, shows session lifecycle log |
| `GET /users` | 200, paginated list (10 items default) |
| `GET /users?page=2&size=3` | 200, page 2, 3 items each |
| `GET /users?search=alice` | 200, filtered to Alice |
| `GET /users?sort_by=name&sort_order=desc` | 200, sorted Z→A |
| `GET /external-call` | 200, shows prod key prefix |
| `GET /my-profile` | 200, user_id=42, uses shared DB session |

#### Viva Questions

1. What is the difference between a regular function dependency and a yield-based dependency?
2. Why does the `finally` block in `get_db()` always execute?
3. How does FastAPI ensure the same `DatabaseSession` is shared within one request?
4. What is a sub-dependency? Give an example from the code.
5. How do dependency overrides enable testing?
6. What is the advantage of `Annotated[Type, Depends(...)]` over just `Depends(...)`?
7. What happens if a yield dependency raises an exception before `yield`?
8. Why is `Depends()` evaluated at route definition time, not call time?

---

## 📁 Updated Repository Structure

```
FastApi/
├── .gitignore
├── README.md
├── EXPERIMENTS_GUIDE.md    ← This file
├── requirements.txt
├── Experiment-1/
│   └── main.py
├── Experiment-2/
│   └── main.py
├── Experiment-3/
│   └── main.py
├── Experiment-4/
│   └── main.py
├── Experiment-5/
│   └── main.py
├── Experiment-6/
│   └── main.py
├── Experiment-7/
│   └── main.py
├── Experiment-8/
│   └── main.py
└── venv/                   ← Ignored by .gitignore
```

---

*Generated from lab manual • Experiments 1–8 implemented and tested*
