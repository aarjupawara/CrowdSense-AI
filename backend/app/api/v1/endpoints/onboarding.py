"""
CrowdSense API v1 - Conversational Onboarding Endpoints
"""

from fastapi import APIRouter, Depends

from backend.app.core.security import (
    AuthenticatedUser,
    get_current_active_user,
    verify_user_ownership,
)
from backend.app.schemas.onboarding import (
    OnboardingChatRequest,
    OnboardingChatResponse,
    OnboardingCompleteResponse,
    OnboardingStartRequest,
    OnboardingStartResponse,
)
from backend.app.services.conversation_service import (
    ConversationService,
    get_conversation_service,
)

router = APIRouter()


@router.post("/start", response_model=OnboardingStartResponse, summary="Start new comfort onboarding conversation")
def start_onboarding(
    request: OnboardingStartRequest,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ConversationService = Depends(get_conversation_service),
) -> OnboardingStartResponse:
    """Begins turn-by-turn dialogue to discover individual sensory comfort tolerances."""
    effective_user_id = request.user_id or current_user.id
    result = service.start_conversation(
        user_id=effective_user_id,
        language_preference=request.language_preference
    )
    return OnboardingStartResponse(**result)


@router.post("/chat", response_model=OnboardingChatResponse, summary="Send message in onboarding conversation")
def chat_onboarding(
    request: OnboardingChatRequest,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ConversationService = Depends(get_conversation_service),
) -> OnboardingChatResponse:
    """Submits user text or selected option, extracts preferences, and advances question."""
    # Verify conversation ownership if user is authenticated
    state = service.get_conversation(request.conversation_id)
    if state and state.get("user_id"):
        verify_user_ownership(state["user_id"], current_user)

    result = service.chat(
        conversation_id=request.conversation_id,
        user_text=request.user_text
    )
    return OnboardingChatResponse(**result)


@router.get("/{conversation_id}", summary="Inspect active onboarding conversation state")
def get_onboarding_state(
    conversation_id: str,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ConversationService = Depends(get_conversation_service),
):
    """Retrieves current dialogue progression and partially compiled profile."""
    state = service.get_conversation(conversation_id)
    if state and state.get("user_id"):
        verify_user_ownership(state["user_id"], current_user)
    return state


@router.post("/{conversation_id}/complete", response_model=OnboardingCompleteResponse, summary="Finalize onboarding conversation")
def complete_onboarding(
    conversation_id: str,
    current_user: AuthenticatedUser = Depends(get_current_active_user),
    service: ConversationService = Depends(get_conversation_service),
) -> OnboardingCompleteResponse:
    """Manually completes the dialogue and compiles final PersonalComfortProfile."""
    state = service.get_conversation(conversation_id)
    if state and state.get("user_id"):
        verify_user_ownership(state["user_id"], current_user)
    result = service.complete_conversation(conversation_id)
    return OnboardingCompleteResponse(**result)

