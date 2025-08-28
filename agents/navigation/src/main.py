import sys
import logging
import asyncio
from pathlib import Path
sys.path.append(str(Path.cwd()))
from core.models import AgentCommand, AgentResponse
from typing import Dict, Any, Literal, Optional
from langgraph.graph import StateGraph, END, START
from langgraph.graph.graph import CompiledGraph # To type hint the compiled graph
from pydantic import BaseModel, Field
from .models import NavState, Browser
from core.models import AI
from tests.browser.test_browser import get_text_by_tag_async, Tags
from core.models import NavigateResponse
logger = logging.getLogger(__name__)

def _select_search_mode(state: NavState) -> NavState:
    pass
def _navigate(state: NavState) -> NavState:
    
    class Answer(BaseModel):
        answer: str
    
    ai = AI()

    prompt = """
    given text: {text}
    given query: {query}
    return the text that answers the query
    """
    text =  "\n".join(asyncio.run(get_text_by_tag_async(state.payload.url, Tags.DIV)))
    ai.vector_db_load(text)
    response = ai.retriever.invoke("query")
    text_retrieved = "\n\n".join([doc.page_content for doc in response])
    prompt_args = {"query": state.payload.query, "text": text_retrieved}
    response = ai.query(
        prompt = prompt, 
        prompt_args = prompt_args,
        structured_output_class=Answer
    )
    state.response = NavigateResponse(
        url=state.payload.url,
        query=state.payload.query,
        answer=response.answer
    )

    return state
def _search_tree(state: NavState) -> NavState:
    breakpoint()
def get_graph(state: NavState) -> CompiledGraph:
    graph = StateGraph(NavState)
    graph.add_node("navigate", _navigate)
    graph.add_node("select_search_mode", _select_search_mode)
    graph.add_node("search_tree", _search_tree)
    graph.add_edge(START, "select_search_mode")
    graph.add_conditional_edges(
        "select_search_mode",
        lambda state: state.action_type.value,
        {
            "navigate": "navigate",
            "search_tree": "search_tree",
        },
    )
    graph.add_edge("search_tree", END)
    graph.add_edge("navigate", END)
    return graph.compile()
def run_navigation_agent(command: AgentCommand) -> AgentResponse:
    state = NavState(
        action_type=command.action_type,
        payload=command.payload,
        browser=Browser(url=command.payload.url)
    )
    graph = get_graph(state)
    state = graph.invoke(state)
    state = NavState(**state)
    return AgentResponse.format_response_from_command(command, state.response)




