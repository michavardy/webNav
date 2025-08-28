#!/usr/bin/env python3
"""
Example script demonstrating Beautiful Soup implementation of element extraction
"""

import asyncio
import sys
from pathlib import Path
sys.path.append(str(Path.cwd()))

from agents.navigation.src.models import Browser

async def main():
    # Example URL
    url = "https://www.example.com"
    
    # Create browser instance
    browser = Browser(url=url)
    
    try:
        # Start the browser
        await browser.start()
        
        print(f"Navigated to: {browser.url}")
        
        # Example 1: Get all elements using Beautiful Soup
        print("\n=== Getting all elements with Beautiful Soup ===")
        all_elements = await browser.get_all_elements_bs4()
        print(f"Found {len(all_elements)} elements")
        
        # Show first 5 elements
        for i, element in enumerate(all_elements[:5]):
            print(f"Element {i+1}: {element['tag']} - {element['text'][:50]}...")
        
        # Example 2: Get elements by CSS selector
        print("\n=== Getting elements by CSS selector ===")
        headings = await browser.get_items_by_selector_bs4("h1, h2, h3")
        print(f"Found {len(headings)} headings")
        for heading in headings:
            print(f"  {heading['tag']}: {heading['text']}")
        
        # Example 3: Get elements by tag name
        print("\n=== Getting elements by tag name ===")
        links = await browser.get_items_by_tag_bs4("a")
        print(f"Found {len(links)} links")
        for link in links[:3]:  # Show first 3 links
            href = link['attrs'].get('href', 'No href')
            print(f"  Link: {link['text'][:30]}... -> {href}")
        
        # Example 4: Get elements by regex pattern
        print("\n=== Getting elements by regex pattern ===")
        # Find elements containing "example" (case insensitive)
        example_elements = await browser.get_items_by_regex_bs4(r"example")
        print(f"Found {len(example_elements)} elements containing 'example'")
        for element in example_elements[:3]:
            print(f"  {element['tag']}: {element['text'][:50]}...")
        
        # Example 5: Get top tags and attributes
        print("\n=== Getting top tags and attributes ===")
        top_tags = await browser.get_top_n_tags_bs4(0.3)  # Top 30% of tags
        print("Top tags:")
        for tag, count in top_tags:
            print(f"  {tag}: {count}")
        
        top_attrs = await browser.get_top_n_attributes_bs4(0.3)  # Top 30% of attributes
        print("Top attributes:")
        for attr, count in top_attrs:
            print(f"  {attr}: {count}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Clean up
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main()) 