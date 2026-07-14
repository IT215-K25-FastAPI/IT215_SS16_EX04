from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from . import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()


@app.get("/courses/{course_id}/students")
def get_students_in_course(course_id: int, db: Session = Depends(database.get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    students_query = (
        db.query(models.Student)
        .join(models.Enrollment, models.Student.id == models.Enrollment.student_id)
        .filter(
            models.Enrollment.course_id == course_id,
            models.Enrollment.status.in_(["STUDYING", "COMPLETED"]),
            models.Student.status == "ACTIVE",
        )
        .distinct()
        .order_by(models.Student.full_name.asc())
        .all()
    )

    return {
        "course_id": course.id,
        "course_name": course.name,
        "total_students": len(students_query),
        "students": [
            {"id": s.id, "full_name": s.full_name, "email": s.email}
            for s in students_query
        ],
    }
