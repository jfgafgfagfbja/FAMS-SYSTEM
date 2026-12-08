"""Schema Pydantic theo module. Giu `from app import schemas; schemas.X` nhu ban goc."""
from app.modules.m01_auth.schemas import *  # noqa: F401,F403  (MOD-01)
from app.modules.m02_catalog.schemas import *  # noqa: F401,F403
from app.modules.m03_training.lecturers_schemas import *  # noqa: F401,F403
from app.modules.m03_training.classes_schemas import *  # noqa: F401,F403
from app.modules.m03_training.schedules_schemas import *  # noqa: F401,F403
from app.modules.m04_learners.schemas.students import *  # noqa: F401,F403
from app.modules.m04_learners.schemas.parents import *  # noqa: F401,F403
from app.modules.m05_faces.schemas.faces import *  # noqa: F401,F403
from app.modules.m06_attendance.schemas.attendance import *  # noqa: F401,F403
from app.modules.m06_attendance.schemas.leaves import *  # noqa: F401,F403
from app.modules.m08_reports.reports_schemas import *  # noqa: F401,F403
from app.modules.m07_notifications.schemas import *  # noqa: F401,F403
from app.modules.m09_audit.schemas import *  # noqa: F401,F403
