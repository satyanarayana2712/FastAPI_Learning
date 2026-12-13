from fastapi import FastAPI,HTTPException,status
app = FastAPI(title="Task Manager App",description="Experiment 2:Routing and Htttp Methods",version="1.0.0")

tasks=[
    {"id":1,"title":"Learn Fast Api routing","completed":False},
    {"id":2,"title":"Build a Crud Api ","completed":False}
]
@app.get("/")
def read_root():
    return {"message":"Fast api is Running"}
# get all the tasks
@app.get("/tasks")
def get_tasks():
    return tasks

#get only completed tasks 
# this must be declared before task id 
@app.get("/task/completed")
def get_completed_tasks():
    return [task for task in tasks if  task["completed"]]

@app.get("/tasks/{task_id}")
def get_task(task_id:int):
    for task in tasks:
        if task["id"]==task_id:
            return task
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="title is required")    

# Post a new tast 
@app.post("/tasks",status_code=status.HTTP_201_CREATED)
def create_task(task:dict):
    if "title" not in task or not task["title"].strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title is required",
        )
    new_id = max((t["id"] for t in tasks),default=0)+1
    new_task={
        "id":new_id,
        "title":task["title"].strip(),
        "completed": task.get("completed",False),
    }
    tasks.append(new_task)
    return new_task

# PUT Replace the entire task 
@app.put("/tasks/{task_id}")
def raplace_task(task_id:int,task:dict):
    for index,existing in enumerate(tasks):
        if existing["id"]==task_id:
           if "title" not in task or not task["title"].strip():
               raise HTTPException(
                   status_code=status.HTTP_400_BAD_REQUEST,
                   detail="title is required for the full replacement"
               )
           updated ={
               "id":task_id,
               "title":task["title"].strip(),
               "completed": task.get("completed",False)
           }
           tasks[index]=updated
           return updated
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"task with {task_id} not found")
# Patch Update only the supplied fields 
@app.patch("/tasks/{task_id}")
def update_task(task_id:int,updates:dict):
    for task in tasks:
        if task["id"]==task_id:
            if "title" in updates:
                if not updates["title"].strip():
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                        detail="Title cannot be empty",)
                task["title"]=updates["title"].strip()
            if "completed" in updates:
                task["completed"]=bool(updates["completed"])
            return task
    raise HTTPException(
        status_code=status.HTTP_404_BAD_REQUEST,
        detail=f"Task with Id {task_id} not found",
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

