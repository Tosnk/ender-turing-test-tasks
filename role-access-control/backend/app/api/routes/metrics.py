from fastapi import APIRouter, Depends
from sqlmodel import col, func, select

from app.api.deps import SessionDep, require_permission
from app.core.permissions import Permission, Role
from app.models import MetricsPublic, User

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get(
    "/",
    dependencies=[Depends(require_permission(Permission.metrics_read))],
    response_model=MetricsPublic,
)
def read_metrics(session: SessionDep) -> MetricsPublic:
    """
    User counts per role and by active status.
    """
    rows = session.exec(
        select(User.role, User.is_active, func.count(col(User.id))).group_by(
            col(User.role), col(User.is_active)
        )
    ).all()

    by_role = dict.fromkeys(Role, 0)
    active = 0
    inactive = 0
    for role, is_active, count in rows:
        by_role[Role(role)] += count
        if is_active:
            active += count
        else:
            inactive += count

    return MetricsPublic(
        total=active + inactive, active=active, inactive=inactive, by_role=by_role
    )
