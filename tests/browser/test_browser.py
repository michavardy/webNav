import logging
import sys  
from pathlib import Path
import asyncio
from typing import List
sys.path.append(str(Path.cwd()))
from typing import Optional, Literal, Any
from pydantic import BaseModel, Field
from agents.navigation.src.models import Browser, Tags, Attributes
from collections import Counter
logger = logging.getLogger(__name__) 

async def get_html_contet_async(url:str) -> str:
    browser = Browser(url=url)
    await browser.start()
    html_content = await browser.get_html()
    await browser.close()
    return html_content
async def get_top_n_tags_async(url:str, n:float) -> Counter:
    browser = Browser(url=url)
    await browser.start()
    top_n_tags = await browser.get_top_n_tags(n)
    await browser.close()
    return top_n_tags
async def get_top_n_attributes_async(url:str, n:float) -> Counter:
    browser = Browser(url=url)
    await browser.start()
    top_n_attributes = await browser.get_top_n_attributes(n)
    await browser.close()
    return top_n_attributes
async def get_text_by_tag_async(url:str, tag:Tags) -> list[str]:
    browser = Browser(url=url)
    await browser.start()
    text = await browser.get_text_by_tag(tag)
    await browser.close()
    return text
async def get_items_by_selector_async(url:str, selector:str) -> list[dict]:
    browser = Browser(url=url)
    await browser.start()
    items = await browser.get_items_by_selector(selector)
    await browser.close()
    return items
async def get_items_by_attribute_substring_async(url:str, attribute:Attributes, substring:str) -> list[dict]:
    browser = Browser(url=url)
    await browser.start()
    items = await browser.get_items_by_attribute_substring(attribute, substring)
    await browser.close()
    return items
async def get_items_by_regex_async(url:str, regex:str) -> list[dict]:
    browser = Browser(url=url)
    await browser.start()
    items = await browser.get_items_by_regex(regex)
    await browser.close()
    return items
async def get_items_by_similarity_search_by_text_async(url:str, text:str) -> list[dict]:
    browser = Browser(url=url)
    await browser.start()
    items = await browser.get_items_by_similarity_search_by_text(text)
    await browser.close()
    return items

def test_get_html():
    url = "https://www.thefactsite.com/100-space-facts/"
    html_content = asyncio.run(get_html_contet_async(url))
    _content = [
        "If Saturn’s rings were",
        "Scientists once believed that the same side of Mercury always faced the Sun.",
        "Jack De Graaf is a BA English Studies graduate and a part-time writer",
        "Latest Facts"
        ]
    for _c in _content:
        assert _c in html_content
def test_get_top_n_tags():
    url = "https://www.thefactsite.com/100-space-facts/"
    tags = asyncio.run(get_top_n_tags_async(url, 0.5))
    assert tags == [('div', 653), ('p', 307), ('img', 249), ('a', 217), ('span', 142), ('h2', 101), ('li', 100), ('ul', 15)]
def test_top_n_attributes():
    url = "https://www.thefactsite.com/100-space-facts/"
    attributes = asyncio.run(get_top_n_attributes_async(url, 0.1))
    assert attributes == [('class', 1271), ('data-slotid', 356), ('style', 276), ('id', 265), ('src', 249), ('decoding', 247), ('alt', 237), ('width', 236), ('height', 236)]
def test_get_text_by_tag():
    url = "https://www.thefactsite.com/100-space-facts/"
    text = asyncio.run(get_text_by_tag_async(url, Tags.DIV))
    text = [t for t in text if t]
    assert len(text) == 100
    assert text[30] == 'NASA.gov'
def test_get_items_by_selector():
    url = "https://www.thefactsite.com/100-space-facts/"
    items = asyncio.run(get_items_by_selector_async(url, "div"))
    assert len(items) == 653
    assert [k for k in items[0].keys()] == ['tag', 'text', 'inner_html', 'attrs']
def test_get_items_by_attribute_substring():
    url = "https://www.thefactsite.com/100-space-facts/"
    items = asyncio.run(get_items_by_attribute_substring_async(url, Attributes.CLASS, "gb-grid-column gb-grid-column"))
    assert len(items) == 20
    assert [k for k in items[0].keys()] == ['tag', 'text', 'inner_html', 'attrs']
    assert items[1]['text'] == '24 Terrific Facts About The Telescope'
def test_get_items_by_regex():
    url = "https://www.thefactsite.com/100-space-facts/"
    items = asyncio.run(get_items_by_regex_async(url, "NASA"))
    assert len(items) == 8
    assert [k for k in items[0].keys()] == ['tag', 'text', 'inner_html', 'attrs']
    assert items[3]['text'] == '“NASA” stands for National Aeronautics and Space Administration.'
def test_similarity_search_by_text():
    url = "https://www.thefactsite.com/100-space-facts/"
    text = "when will halleys comet pass over the earth again?"
    items = asyncio.run(get_items_by_similarity_search_by_text_async(url, text))
    breakpoint()
