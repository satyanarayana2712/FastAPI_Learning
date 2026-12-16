from fastapi import FastAPI, HTTPException, status

app = FastAPI(
    title="Task Manager App",
    description="Experiment 2: Routing and HTTP Methods",
    version="1.0.0",
)

tasks = [
    {"id": 1, "title": "Learn FastAPI routing", "completed": False},
    {"id": 2, "title": "Build a CRUD API", "completed": False},
]

@app.get("/")
def read_root():
    return {"message": "FastAPI is running"}

@app.get("/tasks")
def get_tasks():
    return tasks

# This must be declared before /tasks/{task_id} to avoid collision
@app.get("/tasks/completed")
def get_completed_tasks():
    return [task for task in tasks if task["completed"]]

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task with id {task_id} not found",
    )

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
