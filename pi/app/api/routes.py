from fastapi import APIRouter, Depends, Query, Request

from ..db.models import Event, Settings
from .auth import require_token

router = APIRouter(dependencies=[Depends(require_token)])


@router.get("/status")
def status(request: Request) -> dict:
    return request.app.state.monitor.status()


@router.get("/events")
def events(
    request: Request,
    limit: int = Query(50, ge=1, le=200),
    before_id: int | None = Query(None, ge=1),
) -> list[Event]:
    return request.app.state.monitor.repository.list_events(limit, before_id)


@router.get("/settings")
def get_settings(request: Request) -> Settings:
    return request.app.state.monitor.repository.get_settings()


@router.put("/settings")
async def put_settings(request: Request, settings: Settings) -> Settings:
    request.app.state.monitor.apply_settings(settings)
    return settings


@router.post("/calibrate", status_code=204)
async def calibrate(request: Request) -> None:
    request.app.state.monitor.detector.recalibrate()
