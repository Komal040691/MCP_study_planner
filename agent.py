import os, sys, asyncio
from dotenv import load_dotenv
load_dotenv()

from pathlib import Path
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient

PROJECT_ROOT = Path(__file__).parent.resolve()
SERVER = str(PROJECT_ROOT / "mcp_servers" / "study_planner_server.py")

SYSTEM_PROMPT = """
You are a Study Planner Assistant.

Always use tools:
- add_study_session
- list_sessions
- total_hours_studied
- suggest_next_topic
- study_summary

Never answer from memory when a tool can be used.
"""

MCP_CONFIG = {
    "study_planner": {
        "command": sys.executable,
        "args": [SERVER],
        "transport": "stdio"
    }
}

async def build_agent():
    client = MultiServerMCPClient(MCP_CONFIG)
    tools = await client.get_tools()
    model = ChatOpenAI(model=os.getenv("LLM_MODEL","gpt-4o-mini"), temperature=0)

    def call_model(state: MessagesState):
        msgs = [{"role":"system","content":SYSTEM_PROMPT}] + state["messages"]
        return {"messages":[model.bind_tools(tools).invoke(msgs)]}

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges("call_model", tools_condition)
    builder.add_edge("tools", "call_model")
    return builder.compile()

async def main():
    try:
        graph = await build_agent()
        print("Study Planner Agent Ready")
        while True:
            q = input("You: ")
            if q.lower() in ["quit","exit"]:
                break
            try:
                result = await graph.ainvoke({"messages":[{"role":"user","content":q}]})
                print("\nAgent:", result["messages"][-1].content)
            except Exception as e:
                print(f"\nError processing request: {e}")
    except Exception as e:
        print(f"Startup Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
