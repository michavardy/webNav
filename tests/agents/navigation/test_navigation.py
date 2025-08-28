import pytest
import sys  
from pathlib import Path
sys.path.append(str(Path.cwd()))
from unittest.mock import MagicMock, patch
import uuid
from typing import Optional, List
from core.models import AgentCommand, AgentResponse, NavigatePayload, NavigationActionType, AgentTarget, SearchTreePayload
from agents.navigation.src.main import run_navigation_agent
from typing import Dict, Any


def setup_command(
        agent_target: AgentTarget, 
        action_type: NavigationActionType, 
        url: str, 
        query: Optional[str|List[str]] = None
        ) -> AgentCommand:
    
    if action_type == NavigationActionType.NAVIGATE:
        payload = NavigatePayload(
            action_type=action_type,
            url=url,
            query=query
        )

    elif action_type == NavigationActionType.SEARCH_TREE:
        payload = SearchTreePayload(
            action_type=action_type,
            url=url,
            query=query
        )
        
    return AgentCommand(
        command_id=str(uuid.uuid4()),
        agent_target=agent_target,
        action_type=action_type,
        payload=payload,
        context={},
        trace_context={}
    )
#def test_navigate():
#    command = setup_command(
#        agent_target=AgentTarget.NAVIGATION,
#        action_type=NavigationActionType.NAVIGATE,
#        url="https://www.thefactsite.com/100-space-facts/",
#        query="what is a light year?"
#    )
#    response = run_navigation_agent(command)
#    answer = response.response.answer
#    assert "light year" in answer
#
def test_search_tree():
    target_url = "https://www.eviq.org.au/medical-oncology/skin/melanoma-metastatic/1307-melanoma-metastatic-ipilimumab"

    command = setup_command(
        agent_target=AgentTarget.NAVIGATION,
        action_type=NavigationActionType.SEARCH_TREE,
        url="https://www.eviq.org.au",
        query=[
            "which ipilimumab protocol should be used to treat metastatic Melanoma?", 
            "what are the possible side effects for this protocol?", 
            "when was this protocol first approved?"
        ]
    )
    response = run_navigation_agent(command)
    answer = response.response.answer
    breakpoint()



