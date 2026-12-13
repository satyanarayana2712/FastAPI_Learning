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

## 🛠️ Running the Projects

To run any of the experiments:
1. Navigate into the experiment folder:
   ```bash
   cd Experiment-1  # or Experiment-2, Experiment-3
   ```
2. Run using Uvicorn:
   ```bash
   uvicorn main:app --reload
   ```
3. Open your browser at `http://127.0.0.1:8000/docs` to test the interactive Swagger documentation.
