from agents import Agent, function_tool, ModelSettings
from langchain_community.tools import DuckDuckGoSearchRun


INSTRUCTIONS = (
    "You are a research assistant. Given a search term, you search the web for that term and "
    "produce a concise summary of the results. The summary must 2-3 paragraphs and less than 300 "
    "words. Capture the main points. Write succintly, no need to have complete sentences or good "
    "grammar. This will be consumed by someone synthesizing a report, so its vital you capture the "
    "essence and ignore any fluff. Do not include any additional commentary other than the summary itself."
)

# Create the DuckDuckGo search tool
duckduckgo_search = DuckDuckGoSearchRun()


@function_tool
def ddg_search(query: str) -> str:
    """Searches DuckDuckGo and returns a summary."""
    return duckduckgo_search.run(query)


search_agent = Agent(
    name="Search agent",
    instructions=INSTRUCTIONS,
    tools=[ddg_search],
    model="gpt-4o-mini",
    model_settings=ModelSettings(tool_choice="required"),
)
