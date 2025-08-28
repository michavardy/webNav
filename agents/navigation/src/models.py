from pathlib import Path
import sys
sys.path.append(str(Path.cwd()))
from core.models import AgentCommand, AgentResponse, AllPayloads, AllActionTypes, AllResponses
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
import asyncio
from playwright.async_api import async_playwright, Locator, Browser as PlaywrightBrowser, Page, BrowserContext
import logging
import re
from collections import Counter
from tqdm import tqdm
from enum import Enum
from bs4 import BeautifulSoup
from bs4.element import Tag
from typing import Callable
from langchain_core.documents import Document
from core.models import AI

class Attributes(Enum):
    CLASS = "class"
    ID = "id"
    NAME = "name"
    HREF = "href"
    SRC = "src"
    ALT = "alt"
    TITLE = "title"

class Tags(Enum):
    H1 = "h1"
    H2 = "h2"
    H3 = "h3"
    H4 = "h4"
    H5 = "h5"
    H6 = "h6"
    P = "p"
    A = "a"
    IMG = "img"
    SPAN = "span"
    DIV = "div"
    UL = "ul"
    LI = "li"
    TABLE = "table"
    TD = "td"
    TH = "th"
    TR = "tr"
    COL = "col"
    COLGROUP = "colgroup"
    FORM = "form"
    INPUT = "input"
    BUTTON = "button"
    SELECT = "select"
    OPTION = "option"
    LABEL = "label"
    FIELDSET = "fieldset"
    BR = "br"
    HR = "hr"
    S = "s"
    STRONG = "strong"
    EM = "em"
    I = "i"
    B = "b"

class Link(BaseModel):
    url: str
    text: str

class Node(BaseModel):
    url: str
    top_k_documents: List[Document]
    top_j_links: List[Link]

class SearchTree:
    def __init__(self, url: str, query: List[str], k: int = 3, j: int = 4):
        self.url = url
        self.query = query
        self.k = k
        self.j = j
        self.node_cache = {} # url -> Node
        self.ai = AI()
        self.layers = 0
        self.browser = Browser(url=url)
        self._get_next_node_layer = Node(url=url, top_k_documents=[], top_j_links=[])

    def _get_next_node_layer(self, node: Node) -> None:
        self.layers += 1


class Browser(BaseModel):
    url: str
    playwright: Optional[async_playwright] = Field(default=None, exclude=True) # Exclude from Pydantic model dict/json
    browser: Optional[PlaywrightBrowser] = Field(default=None, exclude=True)
    context: Optional[BrowserContext] = Field(default=None, exclude=True)
    page: Optional[Page] = Field(default=None, exclude=True)
    initial_load_map: Optional[Dict[str, Callable]] = Field(default_factory=lambda: {"html_context": lambda self: self.get_html()})

    class Config:
        arbitrary_types_allowed = True
    async def __aenter__(self) -> 'Browser':
        await self.start()
        return self
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        await self.close()
    async def _perform_initial_loads(self) -> None:
        for attr_name, func_ref in self.initial_load_map.items():
            try:
                setattr(self, attr_name, await func_ref(self))
                logging.info(f"Successfully loaded '{attr_name}' upon startup.")
            except Exception as e:
                logging.error(f"Failed to load '{attr_name}' upon startup: {e}")
    async def start(self) -> None:
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
                headless=True,  # Set to False for debugging (opens a browser window)
                args=['--no-sandbox', '--disable-setuid-sandbox'] # Recommended for Docker environments
            )
        self.context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            )
        self.page = await self.context.new_page()
        if self.url:
            await self.navigate(self.url)
        await self._perform_initial_loads()
    async def close(self) -> None:
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    async def navigate(self, url: str, wait_until: Literal['load', 'domcontentloaded', 'networkidle', 'commit'] = 'networkidle') -> None:
        response = await self.page.goto(url, wait_until=wait_until)
        self.url = self.page.url 
    async def get_html(self) -> str:
        html_content = await self.page.content()
        return html_content
    def extract_all_element_data(self, elements: List[Tag]) -> List[dict]:
        elements_data = []
        for element in elements:
            tag_name = element.name.lower()
            if tag_name not in [tag.value for tag in Tags]:
                continue
                
            element_info = {
                'tag': tag_name,
                'text': element.get_text(strip=True),
                'inner_html': str(element),
            }
            
            # Get all attributes
            attrs = {}
            if element.attrs:
                for attr_name, attr_value in element.attrs.items():
                    if isinstance(attr_value, list):
                        attrs[attr_name] = ' '.join(attr_value)
                    else:
                        attrs[attr_name] = attr_value
            
            element_info['attrs'] = attrs
            elements_data.append(element_info)
        return elements_data
    async def get_items_by_selector(self, selector: str) -> List[dict]:
        html_content = await self.get_html()
        soup = BeautifulSoup(html_content, 'html.parser')
        elements = soup.select(selector)
        return self.extract_all_element_data(elements)
    async def get_items_by_attribute_substring(self, attribute: Attributes, substring: str) -> List[dict]:

        html_content = await self.get_html()
        soup = BeautifulSoup(html_content, 'html.parser')
        
        found_elements = []
        attribute_name_str = attribute.value # Get the string value from the Enum

        for element in soup.find_all(True): # find_all(True) gets all tags
            if attribute_name_str in element.attrs:
                attribute_value = element.attrs[attribute_name_str]
                if isinstance(attribute_value, list):
                    attribute_value = ' '.join(attribute_value)
                if substring in attribute_value:
                    found_elements.append(element)
        return self.extract_all_element_data(found_elements)
    async def get_items_by_regex(self, regex_pattern: str) -> List[dict]:
        html_content = await self.get_html()
        soup = BeautifulSoup(html_content, 'html.parser')
        compiled_regex = re.compile(regex_pattern)
        # Find all elements that contain text matching the regex
        elements = soup.find_all(text=compiled_regex)
        # Get the parent elements since we want the full element, not just text
        parent_elements = [text.parent for text in elements if text.parent]
        return self.extract_all_element_data(parent_elements)
    async def get_all_elements(self) -> List[dict]:
        html_content = await self.get_html()
        soup = BeautifulSoup(html_content, 'html.parser')
        elements = soup.find_all()
        return self.extract_all_element_data(elements)
    async def get_text_by_tag(self, tag:Tags) -> list[str]:
        all_elements_data = await self.get_all_elements()
        tag_text = [el['text'] for el in all_elements_data if el['tag'] == tag.value]
        return tag_text
    async def get_top_n_tags(self, n: float) -> Counter:
        all_elements_data = await self.get_all_elements()
        tag_names = [el['tag'] for el in all_elements_data]
        tag_counts = Counter(tag_names)
        unique_tags_count = len(tag_counts)
        num_to_return = int(n * unique_tags_count)
        return tag_counts.most_common(num_to_return)
    async def get_top_n_attributes(self, n: float) -> Counter:
        all_elements_data = await self.get_all_elements()
        attribute_names = [key for el in all_elements_data for key in el['attrs'].keys() if 'attrs' in el and el['attrs']]
        attribute_counts = Counter(attribute_names)
        unique_attributes_count = len(attribute_counts)
        num_to_return = int(n * unique_attributes_count)
        return attribute_counts.most_common(num_to_return)
    async def get_items_by_similarity_search_by_text(self, text: str) -> List[dict]:
        html_content = await self.get_html()
        soup = BeautifulSoup(html_content, 'html.parser')
        body_text = soup.body.get_text(separator=' ', strip=True) if soup.body else ""
        
        breakpoint()
    
class NavState(BaseModel):
    action_type: AllActionTypes
    payload: AllPayloads
    browser: Browser
    response: Optional[AllResponses] = Field(default=None)



