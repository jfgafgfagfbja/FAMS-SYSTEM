"""Chuyen Student ORM sang schema API."""
from app import schemas
from app.db import models


def face_status_of(student: models.Student) -> str:
    statuses = {embedding.status for embedding in student.embeddings}
    for status in ("approved", "pending", "rejected"):
        if status in statuses:
            return status
    return "none"


def student_out(s: models.Student, out_cls=schemas.StudentOut, **extra):
    return out_cls(
        id=s.id, student_code=s.student_code, full_name=s.user.full_name,
        major=s.major, cohort=s.cohort,
        face_enrolled=any(e.status == "approved" for e in s.embeddings),
        face_status=face_status_of(s),
        consent_given=s.consent_given, consent_version=s.consent_version,
        consent_method=s.consent_method, consent_recorded_by=s.consent_recorded_by,
        faculty_id=s.faculty_id, faculty_name=s.faculty.name if s.faculty else None,
        email=s.user.email,
        **extra,
    )
