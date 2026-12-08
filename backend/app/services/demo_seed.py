from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.models import (
    AuditLog,
    Email,
    FollowUp,
    IntegrationConfig,
    Meeting,
    Note,
    Task,
    Transcript,
    User,
    UserSettings,
)


def seed_demo_data_for_user(db: Session, user: User):
    if db.query(Email).filter(Email.user_id == user.id).count() > 0:
        return

    now = datetime.now(timezone.utc)

    # Integration configs (Astalty in mock mode by default)
    for provider, mode, enabled, status in [
        ("astalty", "mock", False, "not_connected"),
        ("gmail", "mock", True, "mock_connected"),
        ("outlook", "mock", True, "mock_connected"),
        ("teams", "mock", False, "not_connected"),
        ("google_meet", "mock", False, "not_connected"),
        ("zoom", "mock", False, "not_connected"),
    ]:
        db.add(IntegrationConfig(
            user_id=user.id,
            provider=provider,
            mode=mode,
            enabled=enabled,
            status=status,
        ))

    # Demo Emails
    db.add_all([
        Email(
            user_id=user.id,
            provider="gmail",
            sender="sarah.chen@acmecorp.com",
            recipients=[user.email],
            subject="URGENT: Q3 Client Proposal & Compliance Review Due Friday",
            body=(
                "Hi,\n\nPlease review the attached Q3 client proposal and confirm the compliance checklist "
                "before Friday 5:00 PM. We also need to schedule a 30-minute alignment call with the legal team.\n\n"
                "Best,\nSarah Chen"
            ),
            received_at=now - timedelta(hours=3),
            category="client",
            priority="high",
            is_important=True,
            is_processed=False,
            is_simulated=True,
        ),
        Email(
            user_id=user.id,
            provider="outlook",
            sender="david.miller@partnerfirm.io",
            recipients=[user.email],
            subject="Updated Scope of Work for Astalty Migration",
            body=(
                "Hello,\n\nSharing the updated Scope of Work for the upcoming client workspace migration. "
                "Let us know if you have any questions on the timeline.\n\nRegards,\nDavid"
            ),
            received_at=now - timedelta(days=1),
            category="project",
            priority="medium",
            is_important=False,
            is_processed=False,
            is_simulated=True,
        ),
    ])

    # Demo Tasks
    db.add_all([
        Task(
            user_id=user.id,
            title="Prepare Q3 Executive Briefing Deck",
            description="Compile metrics from Q2 and Q3 client engagements.",
            priority="high",
            status="pending",
            due_date=now + timedelta(days=2),
            source_type="manual",
            is_simulated=True,
        ),
        Task(
            user_id=user.id,
            title="Verify client onboarding checklist",
            description="Ensure all compliance documents are signed.",
            priority="medium",
            status="completed",
            due_date=now - timedelta(days=1),
            source_type="manual",
            is_simulated=True,
        ),
    ])

    # Demo Notes
    db.add(Note(
        user_id=user.id,
        title="Client Architecture Notes",
        content="Key requirement: Human-in-the-loop approval before any external sync or email draft.",
        category="architecture",
        tags=["ai", "approval", "astalty"],
        is_pinned=True,
    ))

    # Demo Meeting + Transcript
    meeting = Meeting(
        user_id=user.id,
        provider="teams",
        title="Weekly Product & Client Sync",
        scheduled_at=now + timedelta(hours=5),
        duration_minutes=45,
        status="scheduled",
        is_simulated=True,
    )
    db.add(meeting)
    db.flush()
    db.add(Transcript(
        meeting_id=meeting.id,
        source="manual",
        content=(
            "Alex: Welcome everyone. Today we need to finalize the client onboarding timeline.\n"
            "Maya: We decided to launch the pilot on Monday and send the security questionnaire by Wednesday.\n"
            "Alex: Great. Maya, please follow up with the client IT team on Wednesday."
        ),
    ))

    # Demo Follow-up
    db.add(FollowUp(
        user_id=user.id,
        title="Follow up with Sarah Chen on Q3 Proposal",
        description="Confirm receipt of compliance checklist.",
        due_date=now + timedelta(days=2),
        status="pending",
        source_type="email",
    ))

    # Demo Audit Log
    db.add(AuditLog(
        user_id=user.id,
        action="demo_workspace_initialized",
        entity_type="system",
        details={"message": "Synthetic demonstration data seeded."},
    ))

    db.commit()


def ensure_demo_user(db: Session) -> User:
    demo_email = "demo@aiworkassistant.com"
    user = db.query(User).filter(User.email == demo_email).first()
    if not user:
        user = User(
            email=demo_email,
            full_name="Demo Executive",
            hashed_password=get_password_hash("DemoPass123!"),
            is_active=True,
        )
        db.add(user)
        db.flush()
        db.add(UserSettings(user_id=user.id))
        db.commit()
        db.refresh(user)
    seed_demo_data_for_user(db, user)
    return user
