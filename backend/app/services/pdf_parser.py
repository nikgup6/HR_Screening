import fitz  # PyMuPDF
import re

def extract_from_pdf(file_bytes: bytes):
    doc = fitz.open("pdf", file_bytes)
    text = ""
    links = []
    
    for page in doc:
        text += page.get_text()
        links.extend(page.get_links())
        
    urls = []
    # Extract embedded URI links
    for link in links:
        if "uri" in link:
            urls.append(link["uri"])
            
    # Also extract raw URLs from text using regex as fallback
    text_urls = re.findall(r'(https?://[^\s]+)', text)
    urls.extend(text_urls)
    
    # Clean and deduplicate urls
    cleaned_urls = []
    for u in urls:
        clean_u = u.rstrip(').,"\'')
        if clean_u not in cleaned_urls:
            cleaned_urls.append(clean_u)
            
    github_url = next((u for u in cleaned_urls if "github.com" in u.lower()), None)
    linkedin_url = next((u for u in cleaned_urls if "linkedin.com" in u.lower()), None)
    
    # Portfolio is tricky, try to find non-github/linkedin urls
    portfolio_url = next((u for u in cleaned_urls if "github" not in u.lower() and "linkedin" not in u.lower()), None)
    
    return {
        "text": text,
        "github_url": github_url,
        "linkedin_url": linkedin_url,
        "portfolio_url": portfolio_url
    }
