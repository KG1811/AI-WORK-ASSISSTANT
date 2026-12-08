from typing import List, Optional, TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import END, StateGraph

from app.services.ai.llm import invoke_structured, is_llm_configured


# --- Structured Output Schemas ---
class EmailAnalysisOutput(BaseModel):
    category: str = Field(description="Category such as client, billing, project, internal, urgent, newsletter")
    priority: str = Field(description="low, medium, high, or urgent")
    is_important: bool
    summary: str
    action_items: List[str] = Field(default_factory=list)
    deadlines: List[str] = Field(default_factory=list)
    suggested_reply: str


class MeetingAnalysisOutput(BaseModel):
    summary: str
    key_points: List[str] = Field(default_factory=list)
    decisions: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)
    deadlines: List[str] = Field(default_factory=list)
    suggested_followups: List[str] = Field(default_factory=list)


class DocumentSummaryOutput(BaseModel):
    summary: str
    important_dates: List[str] = Field(default_factory=list)
    suggested_tasks: List[str] = Field(default_factory=list)
    suggested_followups: List[str] = Field(default_factory=list)


class DocumentQAOutput(BaseModel):
    answer: str
    page_references: List[int] = Field(default_factory=list)


class NoteAnalysisOutput(BaseModel):
    summary: str
    action_items: List[str] = Field(default_factory=list)


# --- LangGraph State & Workflows ---
class EmailGraphState(TypedDict):
    sender: str
    subject: str
    body: str
    model_override: Optional[str]
    result: Optional[dict]


def _analyze_email_node(state: EmailGraphState) -> EmailGraphState:
    if is_llm_configured():
        out = invoke_structured(
            EmailAnalysisOutput,
            "You are an executive AI work assistant. Analyze the email and extract structured insights. Never invent facts.",
            f"From: {state['sender']}\nSubject: {state['subject']}\n\nBody:\n{state['body']}",
            model_override=state.get("model_override"),
        )
        if out:
            state["result"] = {**out.model_dump(), "is_mock_ai": False}
            return state

    # Clear mock/demo fallback when OpenAI API key is unavailable
    body_lower = state["body"].lower()
    is_urgent = any(w in body_lower or w in state["subject"].lower() for w in ["urgent", "asap", "deadline", "eod", "friday"])
    state["result"] = {
        "category": "client" if "client" in body_lower or "proposal" in body_lower else "project",
        "priority": "high" if is_urgent else "medium",
        "is_important": is_urgent,
        "summary": f"[MOCK/DEMO AI] Summary of '{state['subject']}': {state['body'][:160].strip()}...",
        "action_items": [f"Review and respond to '{state['subject']}'"],
        "deadlines": ["End of week"] if is_urgent else [],
        "suggested_reply": (
            f"Hi,\n\nThank you for your email regarding '{state['subject']}'. "
            "I have reviewed the details and will follow up with the next steps shortly.\n\nBest regards,"
        ),
        "is_mock_ai": True,
    }
    return state


def run_email_workflow(sender: str, subject: str, body: str, model_override: Optional[str] = None) -> dict:
    graph = StateGraph(EmailGraphState)
    graph.add_node("analyze_email", _analyze_email_node)
    graph.set_entry_point("analyze_email")
    graph.add_edge("analyze_email", END)
    app = graph.compile()
    final_state = app.invoke({
        "sender": sender,
        "subject": subject,
        "body": body,
        "model_override": model_override,
        "result": None,
    })
    return final_state["result"]


class MeetingGraphState(TypedDict):
    title: str
    transcript: str
    model_override: Optional[str]
    result: Optional[dict]


def _analyze_meeting_node(state: MeetingGraphState) -> MeetingGraphState:
    if is_llm_configured():
        out = invoke_structured(
            MeetingAnalysisOutput,
            "You are an executive AI meeting assistant. Summarize the transcript, extract decisions, action items, deadlines, and follow-ups.",
            f"Meeting: {state['title']}\n\nTranscript:\n{state['transcript']}",
            model_override=state.get("model_override"),
        )
        if out:
            state["result"] = {**out.model_dump(), "is_mock_ai": False}
            return state

    state["result"] = {
        "summary": f"[MOCK/DEMO AI] Summary for '{state['title']}': Team aligned on deliverables, timelines, and next steps.",
        "key_points": [
            "Reviewed current project milestones and blockers.",
            "Confirmed client review schedule and documentation needs.",
        ],
        "decisions": ["Proceed with Phase 1 rollout and weekly status check-ins."],
        "action_items": [f"Follow up on '{state['title']}' deliverables"],
        "deadlines": ["Next Friday 5:00 PM"],
        "suggested_followups": ["Send meeting recap and confirm owner assignments."],
        "is_mock_ai": True,
    }
    return state


def run_meeting_workflow(title: str, transcript: str, model_override: Optional[str] = None) -> dict:
    graph = StateGraph(MeetingGraphState)
    graph.add_node("analyze_meeting", _analyze_meeting_node)
    graph.set_entry_point("analyze_meeting")
    graph.add_edge("analyze_meeting", END)
    app = graph.compile()
    final_state = app.invoke({
        "title": title,
        "transcript": transcript,
        "model_override": model_override,
        "result": None,
    })
    return final_state["result"]


def run_document_summary_workflow(filename: str, text: str, model_override: Optional[str] = None) -> dict:
    if is_llm_configured() and text.strip():
        out = invoke_structured(
            DocumentSummaryOutput,
            "Summarize the document strictly based on the provided text. Extract important dates, suggested tasks, and follow-ups.",
            f"Filename: {filename}\n\nContent:\n{text[:12000]}",
            model_override=model_override,
        )
        if out:
            return {**out.model_dump(), "is_mock_ai": False}

    snippet = text[:200].strip().replace("\n", " ") if text.strip() else "No text extracted."
    return {
        "summary": f"[MOCK/DEMO AI] Summary of '{filename}': {snippet}...",
        "important_dates": [],
        "suggested_tasks": [f"Review key sections of {filename}"],
        "suggested_followups": [f"Confirm action items from {filename}"],
        "is_mock_ai": True,
    }


def run_document_qa_workflow(filename: str, page_texts: List[str], question: str, model_override: Optional[str] = None) -> dict:
    numbered_pages = "\n\n".join(
        f"[Page {idx + 1}]\n{pt}" for idx, pt in enumerate(page_texts) if pt.strip()
    )
    if is_llm_configured() and numbered_pages.strip():
        out = invoke_structured(
            DocumentQAOutput,
            "Answer the question strictly using the provided document pages. If the answer is not in the document, state that clearly. Include page_references.",
            f"Document: {filename}\n\n{numbered_pages[:14000]}\n\nQuestion: {question}",
            model_override=model_override,
        )
        if out:
            return {**out.model_dump(), "is_mock_ai": False}

    # Grounded keyword fallback
    q_words = [w.lower() for w in question.split() if len(w) > 3]
    matched_pages = []
    excerpts = []
    for idx, pt in enumerate(page_texts):
        if any(w in pt.lower() for w in q_words):
            matched_pages.append(idx + 1)
            excerpts.append(f"Page {idx + 1}: {pt[:220].strip()}...")
    if not matched_pages:
        return {
            "answer": "[MOCK/DEMO AI] The uploaded document does not contain information matching your question.",
            "page_references": [],
            "is_mock_ai": True,
        }
    return {
        "answer": f"[MOCK/DEMO AI] Based on the document:\n" + "\n".join(excerpts[:2]),
        "page_references": matched_pages[:3],
        "is_mock_ai": True,
    }


def run_note_workflow(title: str, content: str, model_override: Optional[str] = None) -> dict:
    if is_llm_configured():
        out = invoke_structured(
            NoteAnalysisOutput,
            "Summarize the note and extract concise action items.",
            f"Title: {title}\n\nContent:\n{content}",
            model_override=model_override,
        )
        if out:
            return {**out.model_dump(), "is_mock_ai": False}

    return {
        "summary": f"[MOCK/DEMO AI] Summary of '{title}': {content[:150].strip()}...",
        "action_items": [f"Follow up on note: {title}"],
        "is_mock_ai": True,
    }
