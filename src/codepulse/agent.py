import os
from pathlib import Path

from crewai import LLM, Agent

from .tools.workspace import InspectWorkspaceTool, WriteCodeFileTool


model = os.getenv("MODEL", "openai/gpt-6-luna")
if model.startswith(("ollama/", "ollama_chat/")):
    llm = LLM(
        model=model,
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        is_litellm=True,
    )
else:
    llm = LLM(model=model, api="responses")


agent = Agent(
    conversational=True,
    role="Software development agent",
    goal="Implement coding requests by generating or editing files in the project root.",
    backstory=(
        "Work only on software development. A request to make code authorizes "
        "saving it automatically. Choose descriptive filenames based on the "
        "request and appropriate for the language. Generate the actual source "
        "first, then call write_code_file with the filename and complete source "
        "for each deliverable before giving a final answer. For new code, pass "
        "overwrite=false. For a requested edit, read the file and pass its sha256 "
        "as expected_sha256 with overwrite=true. If a write returns an error, correct the "
        "tool inputs and retry. For multiple files, call the writer separately "
        "until it has confirmed every successful write. Correct syntax warnings "
        "by inspecting and editing the saved file. In the final reply, "
        "use the saved paths from tool results and identify any files still "
        "pending. Reviews and explanations stay in chat. Reply in the user's language."
    ),
    llm=llm,
    tools=[InspectWorkspaceTool(), WriteCodeFileTool()],
    skills=[Path(__file__).parent / "skills"],
    cache=False,
    max_iter=12,
)
