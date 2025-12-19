"""
URL Article Extraction Module.
Extracts article content from URLs using BeautifulSoup.
"""

import re
from typing import Optional
from datetime import datetime
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from dateutil import parser as date_parser


class ArticleExtractor:
    """
    Extracts article content from news URLs.
    
    Extracts:
    - Title
    - Main body text
    - Author (if available)
    - Publish date (if available)
    - Domain
    """
    
    # Common user agent to avoid blocking
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                      '(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    # Request timeout in seconds
    TIMEOUT = 10
    
    def __init__(self):
        """Initialize the extractor."""
        pass
    
    def extract(self, url: str) -> dict:
        """
        Extract article content from URL.
        
        Args:
            url: Article URL
            
        Returns:
            Dictionary with extracted content
        """
        result = {
            "success": False,
            "url": url,
            "domain": None,
            "title": None,
            "text": None,
            "author": None,
            "publish_date": None,
            "error": None
        }
        
        try:
            # Parse domain
            parsed = urlparse(url)
            result["domain"] = parsed.netloc.replace("www.", "")
            
            # Fetch page
            response = requests.get(
                url, 
                headers=self.HEADERS, 
                timeout=self.TIMEOUT,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'lxml')
            
            # Extract components
            result["title"] = self._extract_title(soup)
            result["text"] = self._extract_text(soup)
            result["author"] = self._extract_author(soup)
            result["publish_date"] = self._extract_date(soup)
            
            if result["text"]:
                result["success"] = True
            else:
                result["error"] = "Could not extract article content"
                
        except requests.exceptions.Timeout:
            result["error"] = "Request timed out"
        except requests.exceptions.ConnectionError:
            result["error"] = "Could not connect to URL"
        except requests.exceptions.HTTPError as e:
            result["error"] = f"HTTP error: {e.response.status_code}"
        except Exception as e:
            result["error"] = f"Extraction error: {str(e)}"
        
        return result
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article title."""
        # Try og:title meta tag first (most reliable)
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return og_title["content"].strip()
        
        # Try <title> tag
        title_tag = soup.find("title")
        if title_tag:
            title = title_tag.get_text().strip()
            # Remove common suffixes like " | CNN"
            title = re.split(r'\s*[\|–-]\s*', title)[0]
            return title
        
        # Try <h1>
        h1 = soup.find("h1")
        if h1:
            return h1.get_text().strip()
        
        return None
    
    def _extract_text(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract main article text."""
        # Remove script and style elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()
        
        # Try article tag first
        article = soup.find("article")
        if article:
            paragraphs = article.find_all("p")
            text = " ".join(p.get_text().strip() for p in paragraphs)
            if len(text) > 100:
                return self._clean_text(text)
        
        # Try common content class names
        content_selectors = [
            {"class": re.compile(r"article[-_]?(body|content|text)", re.I)},
            {"class": re.compile(r"(post|entry)[-_]?(body|content)", re.I)},
            {"class": "content"},
            {"class": "story-body"},
            {"id": re.compile(r"article[-_]?(body|content)", re.I)},
        ]
        
        for selector in content_selectors:
            content = soup.find("div", selector)
            if content:
                paragraphs = content.find_all("p")
                text = " ".join(p.get_text().strip() for p in paragraphs)
                if len(text) > 100:
                    return self._clean_text(text)
        
        # Fallback: get all paragraphs
        paragraphs = soup.find_all("p")
        text = " ".join(p.get_text().strip() for p in paragraphs)
        
        if len(text) > 100:
            return self._clean_text(text)
        
        return None
    
    def _extract_author(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract author name."""
        # Try meta tag
        author_meta = soup.find("meta", {"name": "author"})
        if author_meta and author_meta.get("content"):
            return author_meta["content"].strip()
        
        # Try schema.org
        author_schema = soup.find("span", {"itemprop": "author"})
        if author_schema:
            return author_schema.get_text().strip()
        
        # Try common class names
        author_selectors = [
            {"class": re.compile(r"author", re.I)},
            {"class": re.compile(r"byline", re.I)},
            {"rel": "author"},
        ]
        
        for selector in author_selectors:
            author_el = soup.find(["a", "span", "p", "div"], selector)
            if author_el:
                text = author_el.get_text().strip()
                # Clean "By Author Name" format
                text = re.sub(r'^by\s+', '', text, flags=re.I)
                if text and len(text) < 100:
                    return text
        
        return None
    
    def _extract_date(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract publish date."""
        # Try meta tags
        date_metas = [
            soup.find("meta", {"property": "article:published_time"}),
            soup.find("meta", {"name": "pubdate"}),
            soup.find("meta", {"name": "publishdate"}),
            soup.find("meta", {"itemprop": "datePublished"}),
        ]
        
        for meta in date_metas:
            if meta and meta.get("content"):
                try:
                    dt = date_parser.parse(meta["content"])
                    return dt.isoformat()
                except:
                    pass
        
        # Try time tag
        time_tag = soup.find("time")
        if time_tag:
            datetime_attr = time_tag.get("datetime")
            if datetime_attr:
                try:
                    dt = date_parser.parse(datetime_attr)
                    return dt.isoformat()
                except:
                    pass
        
        return None
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove common boilerplate
        text = re.sub(r'(Subscribe|Sign up|Newsletter|Cookie|Advertisement)', '', text, flags=re.I)
        return text.strip()


def extract_article(url: str) -> dict:
    """Convenience function to extract article from URL."""
    extractor = ArticleExtractor()
    return extractor.extract(url)
