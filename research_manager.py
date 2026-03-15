import json
import asyncio
from agents import Agent, Runner, trace, gen_trace_id
from search_agent import search_agent
from planner_agent import planner_agent, WebSearchItem, WebSearchPlan
from writer_agent import writer_agent
from email_agent import email_agent


# Wrap each specialist agent as a tool for the manager
planner_tool = planner_agent.as_tool(
    tool_name="plan_searches",
    tool_description=(
        "Plan targeted web searches for a research query. "
        "Pass the original query AND the user's clarifying answers so searches are well-focused. "
        "Returns a JSON list of search items, each with 'query' and 'reason' fields."
    ),
)

search_tool = search_agent.as_tool(
    tool_name="search_web",
    tool_description=(
        "Search the web for a single query and return a 2-3 paragraph summary. "
        "Format the input as: 'Search term: <term>\\nReason for searching: <reason>'. "
        "Call this once per search term — you may call it multiple times in parallel."
    ),
)

writer_tool = writer_agent.as_tool(
    tool_name="write_report",
    tool_description=(
        "Write a comprehensive markdown research report from search results. "
        "Pass the original query and all collected search summaries. "
        "Returns a JSON object with 'markdown_report', 'short_summary', and 'follow_up_questions'."
    ),
)

# Email agent is used as a handoff — control transfers to it at the end
# so it can autonomously format and send the HTML email.



# Manager agent — orchestrates the full pipeline
MANAGER_INSTRUCTIONS = (
    "You are a research manager orchestrating a deep research pipeline. "
    "You will receive a research query together with the user's clarifying answers. "
    "Follow these steps in order:\n\n"
    "1. Call plan_searches, passing BOTH the query and the clarifying answers, "
    "   so the search terms reflect the user's specific interests.\n"
    "2. Call search_web once for each search item returned by plan_searches. "
    "   You may call these in parallel to save time.\n"
    "3. Call write_report with the original query and ALL search summaries concatenated together.\n"
    "4. Hand off to the email agent, passing the 'markdown_report' field from write_report's output, "
    "   so it can send a nicely formatted HTML email.\n\n"
    "Do not skip steps or reorder them. The quality of the final report depends on thorough searching."
)

manager_agent = Agent(
    name="ManagerAgent",
    instructions=MANAGER_INSTRUCTIONS,
    tools=[planner_tool, search_tool, writer_tool],
    handoffs=[email_agent],
    model="gpt-4o",          # use the more capable model for orchestration
)



# ResearchManager — thin async wrapper that drives the agent and streams
# status updates back to the Gradio UI
class ResearchManager:

    async def run(self, query: str, clarifications: str):
        """Run the deep research pipeline, yielding status updates then the final report."""

        trace_id = gen_trace_id()
        with trace("Research trace", trace_id=trace_id):
            trace_url = f"https://platform.openai.com/traces/trace?trace_id={trace_id}"
            print(f"View trace: {trace_url}")
            yield f"**Trace:** [{trace_url}]({trace_url})\n\n"
            yield "🔍 Handing off to research manager...\n\n"

            input_text = (
                f"Research Query: {query}\n\n"
                f"User Clarifications:\n{clarifications}"
            )

            result = await Runner.run(manager_agent, input_text)

            yield "✅ Research complete! Extracting report...\n\n"

            report_md = self._extract_markdown_report(result)
            yield report_md

    def _extract_markdown_report(self, result) -> str:
        """
        Walk the run items to find the write_report tool output and pull
        out the markdown_report field.  Falls back to final_output if not found.
        """
        for item in result.new_items:
            raw_output = getattr(item, "output", None)
            if not raw_output or not isinstance(raw_output, str):
                continue
            try:
                data = json.loads(raw_output)
                if isinstance(data, dict) and "markdown_report" in data:
                    return data["markdown_report"]
            except (json.JSONDecodeError, TypeError):
                continue

        # Fallback — final_output is from the email agent after handoff
        return str(result.final_output) if result.final_output else "Research complete."