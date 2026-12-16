from fastapi import FastAPI,HTTPException,status
from pydantic import BaseModel,EmailStr,Field

app=FastAPI(title="Student Registration API",description="Experimrnt 4 :Request bodies with pydantic",version="1.0.0")

students=[]

class Address(BaseModel):
    city:str=Field( min_length=2,
        max_length=50,
        description="City of residence",
        )
    state:str = Field(
         min_length=2,
        max_length=50,
        description="State of residence",
    )
    pincode:str=Field(
         pattern=r"^\d{6}$",
        description="Six-digit Indian PIN code",
    )

class StudentCreate(BaseModel):
    name:str=Field(
                    min_length=2,
                   max_length=50,
                   description="Full name Of the Student",
                   )
    email:EmailStr=Field(
        description="Valid Email Address"
    )   
    age:int=Field(
        ge=16,
        le=60,
        description="Age Must be between 16 and 60",
    ) 
    subjects:list[str]=Field(
        min_length=1,
        max_length=6,
        description="Between one and 6 subjects"
    )
    address:Address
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
    return {"Message":"Student Registration API is Running"}

@app.get("/students")
def list_students():
    return students

@app.post("/students",status_code=status.HTTP_201_CREATED)
def register_student(student:StudentCreate):
    for existing in students:
        if existing["email"].lower()==student.email.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this Email already Exists",
            )
    new_student = {
        "id": len(students) + 1,
        **student.model_dump(),
    } 
    students.append(new_student)
    return new_student  


 
