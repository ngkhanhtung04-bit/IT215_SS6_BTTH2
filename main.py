from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class Student(BaseModel):
    code: str
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    age: int

@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student: Student):
    if student.age <= 0:
        raise HTTPException(400, "Age must be greater than 0")

    for s in students:
        if s["code"] == student.code:
            raise HTTPException(400, "Code already exists")

    new_id = max([s["id"] for s in students], default=0) + 1

    new_student = {
        "id": new_id,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }

    students.append(new_student)

    return {
        "status": "ok",
        "message": "Thêm học viên thành công",
        "data": new_student
    }

@app.get("/students")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None
):
    result = students

    if keyword:
        keyword = keyword.lower()
        result = [
            s for s in result
            if keyword in s["name"].lower()
            or keyword in s["code"].lower()
            or keyword in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return {
        "status": "ok",
        "message": "Lấy danh sách thành công",
        "data": result
    }

@app.get("/students/{student_id}")
def get_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return {
                "status": "ok",
                "message": "Lấy học viên thành công",
                "data": s
            }

    raise HTTPException(status_code=404, detail="Student not found")

@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            for item in students:
                if item["code"] == student.code and item["id"] != student_id:
                    raise HTTPException(400, "Code already exists")

            updated_student = {
                "id": student_id,
                "code": student.code,
                "name": student.name,
                "email": student.email,
                "age": student.age
            }

            students[index] = updated_student

            return {
                "status": "ok",
                "message": "Cập nhật thành công",
                "data": updated_student
            }

    raise HTTPException(status_code=404, detail="Student not found")

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            deleted = students.pop(index)
            return {
                "status": "ok",
                "message": "Xóa thành công",
                "data": deleted
            }

    raise HTTPException(status_code=404, detail="Student not found")