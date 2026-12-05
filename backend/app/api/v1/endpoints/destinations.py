"""
CrowdSense API v1 - Destination and Sensor Corridors Endpoints
"""


from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.core.security import AuthenticatedUser, get_current_active_user
from backend.app.database.dependencies import get_db_session
from backend.app.repositories.postgres.destination_repository import PostgresDestinationRepository
from backend.app.schemas.destination import DestinationResponse
from backend.app.schemas.saved_destination import (
    SavedDestinationCreate,
    SavedDestinationResponse,
)
from backend.app.services.destination_service import (
    DestinationService,
    get_destination_service,
)

router = APIRouter()


@router.get("", response_model=list[DestinationResponse], summary="List all verified destinations")
def list_destinations(
    service: DestinationService = Depends(get_destination_service)
) -> list[DestinationResponse]:
    """Retrieves list of verified Dublin corridors and sensor locations."""
    return service.list_destinations()


@router.get("/search", response_model=list[DestinationResponse], summary="Search destinations by name")
def search_destinations(
    q: str = Query(..., min_length=1, description="Search query string"),
    service: DestinationService = Depends(get_destination_service)
) -> list[DestinationResponse]:
    """Filters verified destinations by name or sensor channel substring."""
    return service.search_destinations(q)


@router.post(
    "/saved",
    response_model=SavedDestinationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Bookmark a destination for current user",
)
def save_destination(
    request: SavedDestinationCreate,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    session: Session = Depends(get_db_session),
) -> SavedDestinationResponse:
    """Bookmarks a supported destination or corridor to the authenticated user's account."""
    repo = PostgresDestinationRepository(session)
    record = repo.save_destination(
        user_id=current_user.id,
        destination_reference=request.destination_reference,
    )
    return SavedDestinationResponse(
        id=str(record.id),
        user_id=str(record.user_id),
        destination_reference=record.destination_reference,
        created_at=record.created_at,
    )


@router.get(
    "/saved",
    response_model=list[SavedDestinationResponse],
    summary="List all bookmarked destinations for current user",
)
def list_saved_destinations(
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    session: Session = Depends(get_db_session),
) -> list[SavedDestinationResponse]:
    """Retrieves all destinations bookmarked by the authenticated user."""
    repo = PostgresDestinationRepository(session)
    records = repo.get_saved_by_user(current_user.id)
    return [
        SavedDestinationResponse(
            id=str(r.id),
            user_id=str(r.user_id),
            destination_reference=r.destination_reference,
            created_at=r.created_at,
        )
        for r in records
    ]


@router.delete(
    "/saved/{saved_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove a bookmarked destination",
)
def remove_saved_destination(
    saved_id: str,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    session: Session = Depends(get_db_session),
) -> None:
    """Removes a bookmarked destination from the user's account."""
    repo = PostgresDestinationRepository(session)
    deleted = repo.remove_saved_by_id(user_id=current_user.id, saved_id=saved_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved destination not found or not owned by user.",
        )


@router.get("/{destination_id}", response_model=DestinationResponse, summary="Get destination details by ID")

def get_destination(
    destination_id: str,
    service: DestinationService = Depends(get_destination_service)
) -> DestinationResponse:
    """Retrieves detailed coordinates and metadata for a specific destination ID."""
    return service.get_destination(destination_id)
