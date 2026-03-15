import gradio as gr
from dotenv import load_dotenv
from agents import Runner
from clarification_agent import clarification_agent, ClarifyingQuestions
from research_manager import ResearchManager

load_dotenv(override=True)


# Step 1 — generate clarifying questions from the query
async def get_clarifying_questions(query: str):
    """Call the clarification agent and populate the question textboxes."""
    if not query.strip():
        return (
            gr.update(value="", visible=False),
            gr.update(value="", visible=False),
            gr.update(value="", visible=False),
            gr.update(visible=False),
        )

    result = await Runner.run(clarification_agent, f"Research query: {query}")
    qs = result.final_output_as(ClarifyingQuestions).questions

    return (
        gr.update(value=qs[0] if len(qs) > 0 else "", visible=True),
        gr.update(value=qs[1] if len(qs) > 1 else "", visible=True),
        gr.update(value=qs[2] if len(qs) > 2 else "", visible=True),
        gr.update(visible=True),   # reveal the answers + run section
    )


# Step 2 — run the full research pipeline with clarifications
async def run_research(query: str, q1: str, a1: str, q2: str, a2: str, q3: str, a3: str):
    """Build a clarification string and stream the research results."""
    clarifications = (
        f"Q: {q1}\nA: {a1 or '(no answer)'}\n\n"
        f"Q: {q2}\nA: {a2 or '(no answer)'}\n\n"
        f"Q: {q3}\nA: {a3 or '(no answer)'}"
    )
    accumulated = ""
    async for chunk in ResearchManager().run(query, clarifications):
        accumulated += chunk
        yield accumulated


# Gradio UI
with gr.Blocks() as ui:
    gr.Markdown("# 🔬 Deep Research")

    # --- Query row ---
    with gr.Row():
        query_textbox = gr.Textbox(
            label="What topic would you like to research?",
            placeholder="e.g. The impact of large language models on software engineering",
            lines=1,
            scale=5,
        )
        clarify_btn = gr.Button("Get Clarifying Questions ➜", variant="secondary", scale=1)

    # --- Clarification section: each answer box uses the question as its label ---
    with gr.Column(visible=False) as clarification_section:
        gr.Markdown("##### Answer these questions to focus the research:")
        a1 = gr.Textbox(label="Q1", placeholder="Your answer…", lines=1, visible=False)
        a2 = gr.Textbox(label="Q2", placeholder="Your answer…", lines=1, visible=False)
        a3 = gr.Textbox(label="Q3", placeholder="Your answer…", lines=1, visible=False)
        run_button = gr.Button("🚀 Run Research", variant="primary")
 
    report = gr.Markdown(label="Report")

    # --- Wire up events ---
    clarify_btn.click(
        fn=get_clarifying_questions,
        inputs=[query_textbox],
        outputs=[a1, a2, a3, clarification_section],
    )
    query_textbox.submit(
        fn=get_clarifying_questions,
        inputs=[query_textbox],
        outputs=[a1, a2, a3, clarification_section],
    )
 
    run_button.click(
        fn=run_research,
        inputs=[query_textbox, a1, a2, a3],
        outputs=[report],
    )


ui.launch(inbrowser=True)
