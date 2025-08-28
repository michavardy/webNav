# Navigation Agent with Playwright Browser

This module provides a powerful browser automation system using Playwright, built on top of Pydantic models for type safety and easy integration.

## Features

- **Full Playwright Integration**: Complete browser automation capabilities
- **Async/Await Support**: Modern Python async programming
- **Context Manager**: Easy resource management with `async with`
- **HTML Extraction**: Get full HTML content from pages
- **Element Interaction**: Click, type, and interact with page elements
- **Screenshots**: Capture page screenshots
- **JavaScript Execution**: Run custom JavaScript in page context
- **Element Selection**: Find and extract elements by CSS selectors
- **Comprehensive Page Info**: Get title, URL, cookies, and more

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
playwright install chromium
```

## Usage

### Basic Usage with Context Manager (Recommended)

```python
import asyncio
from src.models import Browser

async def main():
    # Create browser instance
    browser = Browser(url="https://example.com")
    
    # Use as async context manager
    async with browser as b:
        # Get page HTML
        html = await b.get_html()
        print(f"Page HTML: {html[:200]}...")
        
        # Navigate to another page
        await b.navigate("https://httpbin.org/html")
        
        # Get page title
        page_info = await b.get_page_info()
        print(f"Page title: {page_info['title']}")

asyncio.run(main())
```

### Manual Browser Management

```python
import asyncio
from src.models import Browser

async def main():
    browser = Browser(url="https://google.com")
    
    try:
        await browser.start()
        
        # Type in search box
        await browser.type_text('input[name="q"]', "Python Playwright")
        
        # Click search button
        await browser.click('input[name="btnK"]')
        
        # Wait for results
        await browser.wait_for_selector('#search')
        
        # Get search results
        results = await browser.get_elements('.g')
        print(f"Found {len(results)} results")
        
    finally:
        await browser.close()

asyncio.run(main())
```

## Browser Methods

### Core Methods

- `start()`: Initialize the browser session
- `close()`: Clean up browser resources
- `navigate(url)`: Navigate to a URL
- `get_html()`: Get current page HTML
- `get_text()`: Get current page text content

### Element Interaction

- `click(selector)`: Click an element by CSS selector
- `type_text(selector, text)`: Type text into an input field
- `wait_for_selector(selector, timeout)`: Wait for an element to appear
- `get_elements(selector)`: Get all elements matching a selector

### Advanced Features

- `screenshot(path=None)`: Take a screenshot (returns bytes or saves to file)
- `execute_script(script)`: Execute JavaScript in page context
- `get_page_info()`: Get comprehensive page information

## Example Use Cases

### Web Scraping

```python
async def scrape_news():
    browser = Browser(url="https://news.ycombinator.com")
    
    async with browser as b:
        # Get all news titles
        titles = await b.get_elements('.titleline > a')
        
        for title in titles[:10]:  # First 10 titles
            print(f"Title: {title['text_content']}")
            print(f"Link: {title['attributes'].get('href', 'N/A')}")
            print("---")
```

### Form Filling

```python
async def fill_form():
    browser = Browser(url="https://httpbin.org/forms/post")
    
    async with browser as b:
        # Fill form fields
        await b.type_text('input[name="custname"]', "John Doe")
        await b.type_text('input[name="custtel"]', "123-456-7890")
        await b.type_text('textarea[name="custcomment"]', "This is a test comment")
        
        # Submit form
        await b.click('input[type="submit"]')
        
        # Wait for response
        await b.wait_for_selector('pre')
        
        # Get response
        response = await b.get_text()
        print("Form submission response:", response)
```

### Screenshot Capture

```python
async def capture_screenshots():
    urls = ["https://google.com", "https://github.com", "https://stackoverflow.com"]
    
    for url in urls:
        browser = Browser(url=url)
        
        async with browser as b:
            # Take screenshot
            screenshot = await b.screenshot(f"screenshot_{url.split('//')[1].replace('/', '_')}.png")
            print(f"Screenshot saved for {url}")
```

## Configuration

The browser can be configured with various options:

- **Headless Mode**: Set `headless=False` in the `start()` method for debugging
- **Viewport Size**: Configure in the browser context creation
- **User Agent**: Customize the user agent string
- **Browser Arguments**: Add additional Chrome/Chromium arguments

## Error Handling

All methods include proper error handling and logging. Check the logs for detailed error information:

```python
import logging
logging.basicConfig(level=logging.INFO)
```

## Dependencies

- `playwright>=1.40.0`: Browser automation
- `pydantic>=2.0.0`: Data validation and settings
- `asyncio`: Async programming support
- `typing-extensions`: Type hints support

## Running Examples

To run the provided examples:

```bash
cd agents/navigation/src
python browser_example.py
```

This will demonstrate various browser capabilities including navigation, HTML extraction, element interaction, and more. 