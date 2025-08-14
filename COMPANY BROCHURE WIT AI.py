# ============================================================================
# BUSINESS BROCHURE GENERATOR - COMPLETE CODE
# ============================================================================
# This application scrapes company websites and generates professional brochures
# using AI analysis of the content and relevant pages.

# ============================================================================
# BLOCK 1: IMPORTS
# ============================================================================
# Import all necessary libraries for web scraping, AI processing, and data handling

import os  # For accessing environment variables (API keys)
import requests  # For making HTTP requests to fetch web pages
import json  # For parsing and handling JSON data structures
from typing import List  # For type hints (better code documentation)
from dotenv import load_dotenv  # For loading environment variables from .env file
from bs4 import BeautifulSoup  # For parsing HTML and extracting data from web pages
from IPython.display import Markdown, display, update_display  # For Jupyter notebook display functionality
from openai import OpenAI  # For interacting with OpenAI's GPT models

# ============================================================================
# BLOCK 2: INITIALIZATION AND CONSTANTS
# ============================================================================
# Set up secure API connection and validate configuration

# Load environment variables from .env file, overriding any existing ones
load_dotenv(override=True)

# Retrieve OpenAI API key from environment variables (keeps it secure)
api_key = os.getenv('OPENAI_API_KEY')

# Validate the API key format to catch setup errors early
if api_key and api_key.startswith('sk-proj-') and len(api_key)>10:
    print("API key looks good so far")
else:
    print("There might be a problem with your API key? Please visit the troubleshooting notebook!")

# Set the AI model to use (gpt-4o-mini is cost-effective and fast)
MODEL = 'gpt-4o-mini'

# Create OpenAI client instance (automatically uses API key from environment)
openai = OpenAI()

# ============================================================================
# BLOCK 3: WEBSITE CLASS DEFINITION
# ============================================================================
# Core web scraping functionality encapsulated in a reusable class

# HTTP headers to mimic a real browser and avoid being blocked by anti-bot systems
headers = {
    # This User-Agent string makes our requests look like they're coming from Chrome
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}

class Website:
    """
    A utility class to represent a Website that we have scraped, now with links
    Handles fetching, parsing, and cleaning web content for AI analysis
    """

    def __init__(self, url):
        # Store the original URL for reference
        self.url = url
        
        # Make HTTP request to fetch the webpage content, using browser headers to avoid blocking
        response = requests.get(url, headers=headers)
        
        # Store the raw HTML content from the response
        self.body = response.content
        
        # Parse the HTML content using BeautifulSoup for easy navigation and extraction
        soup = BeautifulSoup(self.body, 'html.parser')
        
        # Extract the page title, with fallback text if no title exists
        self.title = soup.title.string if soup.title else "No title found"
        
        # Check if the page has a body element before processing
        if soup.body:
            # Find and remove irrelevant HTML elements that don't contain useful text
            for irrelevant in soup.body(["script", "style", "img", "input"]):
                # Completely remove these elements from the HTML structure
                irrelevant.decompose()
            
            # Extract clean text from the body, with line breaks preserved and whitespace trimmed
            self.text = soup.body.get_text(separator="\n", strip=True)
        else:
            # Handle edge case where page has no body element
            self.text = ""
        
        # Extract all href attributes from anchor tags (links) on the page
        links = [link.get('href') for link in soup.find_all('a')]
        
        # Filter out empty or None links, keeping only valid ones
        self.links = [link for link in links if link]

    def get_contents(self):
        # Return a formatted string combining title and content for easy display/processing
        return f"Webpage Title:\n{self.title}\nWebpage Contents:\n{self.text}\n\n"

# ============================================================================
# BLOCK 4: TEST THE WEBSITE CLASS
# ============================================================================
# Quick test to see the Website class in action and inspect extracted links

# Create a Website instance for testing (Edward Donner's personal site)
ed = Website("https://edwarddonner.com")

# Display all the links found on the page
ed.links

# ============================================================================
# BLOCK 5: AI LINK ANALYSIS SETUP
# ============================================================================
# Define prompts for AI to analyze and filter relevant links

# System prompt that defines the AI's role and response format
link_system_prompt = "You are provided with a list of links found on a webpage. \
You are able to decide which of the links would be most relevant to include in a brochure about the company, \
such as links to an About page, or a Company page, or Careers/Jobs pages.\n"

# Add example JSON response format (one-shot prompting technique)
link_system_prompt += "You should respond in JSON as in this example:"
link_system_prompt += """
{
    "links": [
        {"type": "about page", "url": "https://full.url/goes/here/about"},
        {"type": "careers page": "url": "https://another.full.url/careers"}
    ]
}
"""

# Display the complete system prompt
print(link_system_prompt)

# ============================================================================
# BLOCK 6: LINK ANALYSIS USER PROMPT FUNCTION
# ============================================================================
# Function to create user prompt with actual website links

def get_links_user_prompt(website):
    # Start building the user prompt with website URL context
    user_prompt = f"Here is the list of links on the website of {website.url} - "
    
    # Add instructions for link selection and format requirements
    user_prompt += "please decide which of these are relevant web links for a brochure about the company, respond with the full https URL in JSON format. \
Do not include Terms of Service, Privacy, email links.\n"
    
    # Add the actual links from the website for AI to analyze
    user_prompt += "Links (some might be relative links):\n"
    user_prompt += "\n".join(website.links)
    
    return user_prompt

# Test the user prompt function with Edward's website
print(get_links_user_prompt(ed))

# ============================================================================
# BLOCK 7: GET RELEVANT LINKS FUNCTION
# ============================================================================
# Main function that uses AI to identify relevant links from a website

def get_links(url):
    # Create Website instance to scrape the given URL
    website = Website(url)
    
    # Make API call to OpenAI to analyze and filter links
    response = openai.chat.completions.create(
        model=MODEL,  # Use the model defined earlier
        messages=[
            # System message defines the AI's role and response format
            {"role": "system", "content": link_system_prompt},
            # User message provides the actual links to analyze
            {"role": "user", "content": get_links_user_prompt(website)}
      ],
        # Force JSON response format for structured output
        response_format={"type": "json_object"}
    )
    
    # Extract the response content and parse as JSON
    result = response.choices[0].message.content
    return json.loads(result)

# ============================================================================
# BLOCK 8: TEST LINK ANALYSIS
# ============================================================================
# Test the link analysis functionality with HuggingFace website

# Create Website instance for HuggingFace (Anthropic site is harder to scrape)
huggingface = Website("https://huggingface.co")

# Display all links found on HuggingFace homepage
huggingface.links

# Test the AI link analysis on HuggingFace
get_links("https://huggingface.co")

# ============================================================================
# BLOCK 9: COMPREHENSIVE CONTENT GATHERING
# ============================================================================
# Function to gather content from main page and all relevant sub-pages

def get_all_details(url):
    # Start with the landing page content
    result = "Landing page:\n"
    result += Website(url).get_contents()
    
    # Get AI-identified relevant links
    links = get_links(url)
    print("Found links:", links)  # Debug output to see what links were selected
    
    # Scrape content from each relevant link
    for link in links["links"]:
        # Add section header for each page type
        result += f"\n\n{link['type']}\n"
        # Scrape and add content from the relevant page
        result += Website(link["url"]).get_contents()
    
    return result

# Test comprehensive content gathering with HuggingFace
print(get_all_details("https://huggingface.co"))

# ============================================================================
# BLOCK 10: BROCHURE GENERATION SETUP
# ============================================================================
# Define the AI system prompt for creating professional brochures

# System prompt for brochure generation (professional tone)
system_prompt = "You are an assistant that analyzes the contents of several relevant pages from a company website \
and creates a short brochure about the company for prospective customers, investors and recruits. Respond in markdown.\
Include details of company culture, customers and careers/jobs if you have the information."

# Alternative humorous version (commented out):
# system_prompt = "You are an assistant that analyzes the contents of several relevant pages from a company website \
# and creates a short humorous, entertaining, jokey brochure about the company for prospective customers, investors and recruits. Respond in markdown.\
# Include details of company culture, customers and careers/jobs if you have the information."

# ============================================================================
# BLOCK 11: BROCHURE USER PROMPT FUNCTION
# ============================================================================
# Function to create user prompt for brochure generation

def get_brochure_user_prompt(company_name, url):
    # Start with company context
    user_prompt = f"You are looking at a company called: {company_name}\n"
    
    # Add instructions for brochure creation
    user_prompt += f"Here are the contents of its landing page and other relevant pages; use this information to build a short brochure of the company in markdown.\n"
    
    # Add all the scraped content from main and relevant pages
    user_prompt += get_all_details(url)
    
    # Truncate if too long (API limits)
    user_prompt = user_prompt[:5_000]  # Keep within 5,000 characters
    
    return user_prompt

# Test brochure user prompt generation
get_brochure_user_prompt("HuggingFace", "https://huggingface.co")

# ============================================================================
# BLOCK 12: BASIC BROCHURE CREATION
# ============================================================================
# Function to create brochure with standard display

def create_brochure(company_name, url):
    # Make API call to generate brochure
    response = openai.chat.completions.create(
        model=MODEL,
        messages=[
            # System message defines brochure creation role
            {"role": "system", "content": system_prompt},
            # User message provides all company content
            {"role": "user", "content": get_brochure_user_prompt(company_name, url)}
          ],
    )
    
    # Extract the generated brochure content
    result = response.choices[0].message.content
    
    # Display as formatted markdown in Jupyter notebook
    display(Markdown(result))

# Test basic brochure creation
create_brochure("HuggingFace", "https://huggingface.co")

# ============================================================================
# BLOCK 13: STREAMING BROCHURE CREATION
# ============================================================================
# Enhanced version with typewriter effect for better user experience

def stream_brochure(company_name, url):
    # Create streaming API call for real-time response
    stream = openai.chat.completions.create(
        model=MODEL,
        messages=[
            # Same system and user messages as before
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": get_brochure_user_prompt(company_name, url)}
          ],
        stream=True  # Enable streaming response
    )
    
    # Initialize response accumulator and display handle
    response = ""
    display_handle = display(Markdown(""), display_id=True)
    
    # Process each chunk of the streaming response
    for chunk in stream:
        # Add new content to response (handle None values)
        response += chunk.choices[0].delta.content or ''
        
        # Clean up markdown formatting artifacts
        response = response.replace("```","").replace("markdown", "")
        
        # Update the display with accumulated response (typewriter effect)
        update_display(Markdown(response), display_id=display_handle.display_id)

# Test streaming brochure creation
stream_brochure("HuggingFace", "https://huggingface.co")

# Example with humorous tone (if system prompt is changed):
# stream_brochure("HuggingFace", "https://huggingface.co")



        
