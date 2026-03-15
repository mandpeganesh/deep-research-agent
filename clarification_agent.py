from pydantic import BaseModel, Field
from agents import Agent


INSTRUCTIONS = (
    "You are a research assistant. Given a research query, generate exactly 3 clarifying questions "
    "that will help produce a more targeted, relevant research report. "
    "Focus on: (1) scope or depth — how broad vs. specific should the research be, "
    "(2) angle or perspective — e.g. technical, business, historical, comparative, "
    "(3) intent — what will the user do with this research (academic paper, business decision, personal curiosity). "
    "Keep each question concise and direct."
)


class ClarifyingQuestions(BaseModel):
    questions: list[str] = Field(description="Exactly 3 clarifying questions for the user.")


clarification_agent = Agent(
    name="ClarificationAgent",
    instructions=INSTRUCTIONS,
    model="gpt-4o-mini",
    output_type=ClarifyingQuestions,
)