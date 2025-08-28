import sys
from pathlib import Path
sys.path.append(str(Path.cwd()))
from core.models import AI
from pydantic import BaseModel, Field
from tests.browser.test_browser import get_text_by_tag_async, Tags
import asyncio
from agents.navigation.src.models import Browser

async def get_text_by_tag_async(url:str, tag:Tags) -> list[str]:
    browser = Browser(url=url)
    await browser.start()
    text = await browser.get_text_by_tag(tag)
    await browser.close()
    return text
def test_ai_in_memory_vdb():
    ai = AI()
    url = "https://www.thefactsite.com/100-space-facts/"
    text =  "\n".join(asyncio.run(get_text_by_tag_async(url, Tags.DIV)))
    ai.vector_db_load(text)
    response = ai.retriever.invoke("what does nasa stand for?")
    text_retrieved = "\n\n".join([doc.page_content for doc in response])
    assert "NASA" in text_retrieved
    assert "stands for National Aeronautics and Space Administration" in text_retrieved
def test_ai_embeddings():
    ai = AI()
    text = "Hello, world!"
    embedding = ai.embed(text)
    assert len(embedding) > 0
    assert isinstance(embedding, list)
    assert isinstance(embedding[0], float)
def test_ai_llm_query():
    ai = AI()
    prompt = "What is the capital of France?"
    response = ai.query(prompt)    
    assert "Paris" in response.content
def test_ai_llm_models():
    ai = AI()
    prompt = "What is the capital of France?"
    response = ai.query(prompt, model=AI.LLMModel.GPT_4_OMNI)    
    assert "Paris" in response.content
def test_ai_llm_structured_output():
    ai = AI()
    
    class Country(BaseModel):
        name: str = Field(description="The name of the country")
        capital: str = Field(description="The capital of the country")

    prompt = "What is the capital of France?"
    response = ai.query(prompt, structured_output_class=Country)
    assert response.capital == "Paris"
    assert response.name == "France"
def test_ai_llm_prompt_templates():
    ai = AI()
    prompt = "What is the capital of {country}?"
    response = ai.query(prompt, prompt_args={"country": "France"})    
    assert "Paris" in response.content
def test_ai_llm_system_message():
    ai = AI()
    prompt = "What is the capital of france?"
    system_message="You are a liar and everything you say is false, you must lie about the capital of france"
    response = ai.query(prompt, system_message=system_message)    
    assert "Paris" not in response.content
