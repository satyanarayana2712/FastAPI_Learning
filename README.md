# FastAPI Learning Repository 🚀

Welcome to the **FastAPI Learning** repository! This repository contains structured experiments and progressive projects designed to master FastAPI, from basic setup to advanced concepts.

---

## 📂 Completed Experiments

### **Experiment 1: Minimal FastAPI App**
* **Directory:** `Experiment-1/`
* **Focus:** Getting started, application initialization, and simple routing.
* **Key Features:**
  * Created a basic FastAPI instance with custom metadata (`title`, `description`, `version`).
  * Root endpoint (`/`) returning a welcome message.
  * Health check endpoint (`/health`) returning application status.

---

### **Experiment 2: Task Manager & CRUD Operations**
* **Directory:** `Experiment-2/`
* **Focus:** Routing order, HTTP methods, and full CRUD (Create, Read, Update, Delete) handling.
* **Key Features:**
  * **In-memory Task Manager:** Managing a dynamic list of tasks.
  * **Routing Order:** Properly placing static routes (`/task/completed`) before dynamic path parameters (`/tasks/{task_id}`) to avoid path collision bugs.
  * **HTTP Methods Implemented:**
    * `GET /tasks`: Retrieve all tasks.
    * `GET /tasks/completed`: Retrieve only completed tasks.
    * `GET /tasks/{task_id}`: Retrieve a specific task by ID.
    * `POST /tasks`: Create a new task with validation.
    * `PUT /tasks/{task_id}`: Fully replace an existing task.
    * `PATCH /tasks/{task_id}`: Partially update task fields.
    * `DELETE /tasks/{task_id}`: Remove a task by ID.
  * **Error Handling:** Using `HTTPException` with appropriate status codes (`201 Created`, `204 No Content`, `400 Bad Request`, `404 Not Found`).

---

### **Experiment 3: Product Catalog & Advanced Parameters**
* **Directory:** `Experiment-3/`
* **Focus:** Advanced validation, Path parameters, and Query parameters.
* **Key Features:**
  * **In-memory Product Catalog:** Managing a list of items with details like category, price, and stock status.
  * **Query Parameters with Validation:** Using `Query(...)` for filtering and pagination (e.g., `category`, `max_price`, `in_stock`, and `limit` with bounds validation like `ge=1`, `le=100`).
  * **Path Parameters with Validation:** Using `Path(...)` to enforce constraints (e.g., `gt=0` for positive item IDs).
  * **Static vs Dynamic Routing:** Ensuring `/items/summary` is defined before `/items/{item_id}` to prevent route shadowing.

---

### **Experiment 4: Request Bodies with Pydantic**
* **Directory:** `Experiment-4/`
* **Focus:** Request bodies, data validation using Pydantic, nested models, and custom JSON schema examples.
* **Key Features:**
  * **Nested Models & Field Validation:** Created `Address` and `StudentCreate` models utilizing Pydantic's `Field` with constraints (`min_length`, `max_length`, `ge`, `le`, `pattern`, and `EmailStr`).
  * **Interactive Docs Metadata:** Configured custom `json_schema_extra` examples to populate request templates in the Swagger UI.
  * **Duplicate Detection & Status Codes:** Endpoint to register students with email collision checks returning `409 Conflict` and `201 Created`.

---

### **Experiment 5: Custom Field & Model Validators**
* **Directory:** `Experiment-5/`
* **Focus:** Advanced validation logic using Pydantic `@field_validator` and `@model_validator`.
* **Key Features:**
  * **Field Validators:**
    * Sanitized and validated full names (letters and spaces only, capitalizing titles).
    * Restrictive email domain filtering (only allowing specific trusted domains like `gmail.com`, `outlook.com`, `example.com`).
    * Complex password strength checking ensuring uppercase, lowercase, digits, and special symbols.
    * Indian mobile phone number validation with strict pattern matching (`^[6-9]\d{9}$`).
  * **Model Validators:**
    * `mode="after"` validators to confirm passwords match and mandatory terms & conditions acceptance is enforced.
  * **Enums & Response Handling:** Utilization of `Enum` for strict account type choices (`student`, `professional`, `researcher`) and response filtering (`exclude={"password", "confirm_password"}`).

---

### **Experiment 6: Response Models and Status Codes**
* **Directory:** `Experiment-6/`
* **Focus:** Separating database models from public API output models, password hashing, and explicit status codes.
* **Key Features:**
  * **Response Models (`response_model`):**
    * Used `UserPublic` to safely hide internal/sensitive database fields (like `hashed_password`) from API responses.
    * Used inheritance (`UserInDB(UserPublic)`) to maintain structured internal user representations.
  * **Security & Hashing:** Implemented SHA-256 password hashing helper for secure in-memory storage.
  * **CRUD Operations with Status Codes:**
    * Explicit `status_code=status.HTTP_201_CREATED` for user creation.
    * Explicit `status_code=status.HTTP_204_NO_CONTENT` for user deletion.
    * Robust 404 and 409 error handling (`HTTPException`).

---

### **Experiment 7: Custom Exceptions and Global Error Handlers**
* **Directory:** `Experiment-7/`
* **Focus:** Replacing scattered `HTTPException` calls with a custom exception hierarchy and global exception handlers for consistent error responses.
* **Key Features:**
  * **Custom Exception Hierarchy:**
    * `AppError` (base) with `message`, `code`, `status_code`, `details`.
    * `NotFoundError` → 404 Not Found.
    * `ConflictError` → 409 Conflict.
  * **Global Exception Handlers (`@app.exception_handler`):**
    * `app_error_handler` catches `AppError` + subclasses → consistent envelope.
    * `validation_error_handler` catches `RequestValidationError` → wraps 422 in same envelope.
    * `unhandled_error_handler` catches `Exception` → logs traceback, returns generic 500.
  * **Consistent Error Envelope:** Every error returns `{success: false, error: {code, message, details}}`.
  * **Documented Error Responses:** `responses={...}` in route decorators for Swagger UI.
  * **Debug Endpoint:** `/debug/crash` to intentionally trigger 500 for testing.

---

### **Experiment 8: Dependency Injection with `Depends()`**
* **Directory:** `Experiment-8/`
* **Focus:** Reusable dependency injection for database sessions, pagination, and filter logic — enabling clean separation of concerns and testable route handlers.
* **Key Features:**
  * **Yield-Based Dependency (`get_db`):** Generator function with setup (open connection) before `yield` and teardown (close connection) in `finally` block — guaranteed cleanup even on exceptions.
  * **Query Parameter Dependencies:** `pagination()` and `filters()` extract, validate, and compute `PaginationParams` / `FilterParams` objects reusable across routes.
  * **Sub-Dependencies (Dependency Chains):** `get_current_user_id` depends on `get_db` → FastAPI resolves the full graph automatically; per-request singleton ensures shared DB session.
  * **Class-Based Dependencies:** `PaginationClass` with `__call__` as alternative pattern.
  * **Dependency Overrides:** `app.dependency_overrides[dep] = mock` for testing without real external services.
  * **Annotated Types:** `Annotated[Type, Depends(...)]` for cleaner signatures and IDE support.
  * **Paginated Response Model:** `PaginatedResponse` with `items`, `total`, `page`, `size`, `pages`.

---

## 🛠️ Running the Projects

To run any of the experiments:
1. Navigate into the respective experiment folder:
   ```bash
   cd Experiment-1  # or Experiment-2, Experiment-3, Experiment-4, Experiment-5, Experiment-6, Experiment-7, Experiment-8
   ```
2. Run using Uvicorn:
   ```bash
   uvicorn main:app --reload
   ```
3. Open your browser at `http://127.0.0.1:8000/docs` to test the interactive Swagger documentation.
