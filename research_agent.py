"""Research Agent with Web Search and Reasoning Chains"""

import os
import json
import hashlib
import time
import subprocess
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import re
from pathlib import Path

@dataclass
class SearchResult:
    """Represents a single search result"""
    query: str
    url: str
    content: str
    timestamp: str
    reasoning: str
    
@dataclass
class ReasoningStep:
    """Represents a step in the reasoning chain"""
    step_number: int
    action: str
    query: str
    result_summary: str
    next_steps: List[str]
    confidence: float

class DiskCache:
    """Simple disk-based caching for search results"""
    
    def __init__(self, cache_dir: str = ".cache/searches"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.cache_dir / "index.json"
        self.max_age_days = 7
        self._load_index()
    
    def _load_index(self):
        """Load cache index from disk"""
        if self.index_file.exists():
            with open(self.index_file, 'r') as f:
                self.index = json.load(f)
        else:
            self.index = {}
    
    def _save_index(self):
        """Save cache index to disk"""
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)
    
    def _get_cache_key(self, query: str, url: str = "") -> str:
        """Generate cache key from query and URL"""
        combined = f"{query}|{url}"
        return hashlib.md5(combined.encode()).hexdigest()
    
    def get(self, query: str, url: str = "") -> Optional[str]:
        """Get cached result if exists and not expired"""
        cache_key = self._get_cache_key(query, url)
        
        if cache_key in self.index:
            entry = self.index[cache_key]
            cached_time = datetime.fromisoformat(entry['timestamp'])
            if datetime.now() - cached_time < timedelta(days=self.max_age_days):
                cache_file = self.cache_dir / f"{cache_key}.txt"
                if cache_file.exists():
                    return cache_file.read_text()
        
        return None
    
    def set(self, query: str, content: str, url: str = ""):
        """Cache a search result"""
        cache_key = self._get_cache_key(query, url)
        cache_file = self.cache_dir / f"{cache_key}.txt"
        
        cache_file.write_text(content)
        self.index[cache_key] = {
            'query': query,
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'file': str(cache_file)
        }
        self._save_index()
    
    def clear_expired(self):
        """Remove expired cache entries"""
        now = datetime.now()
        expired_keys = []
        
        for key, entry in self.index.items():
            cached_time = datetime.fromisoformat(entry['timestamp'])
            if now - cached_time > timedelta(days=self.max_age_days):
                expired_keys.append(key)
                cache_file = Path(entry['file'])
                if cache_file.exists():
                    cache_file.unlink()
        
        for key in expired_keys:
            del self.index[key]
        
        if expired_keys:
            self._save_index()

class ResearchAgent:
    """Agent capable of web searches with reasoning chains"""
    
    def __init__(self, cache_dir: str = ".cache/searches"):
        self.cache = DiskCache(cache_dir)
        self.reasoning_chain: List[ReasoningStep] = []
        self.search_history: List[SearchResult] = []
        self.max_retries = 3
        self.retry_delay = 2
    
    def _execute_search(self, query: str, url: str = "") -> Optional[str]:
        """Execute a web search using lynx"""
        # Check cache first
        cached = self.cache.get(query, url)
        if cached:
            print(f"[Cache Hit] Using cached result for: {query[:50]}...")
            return cached
        
        # Construct search URL if not provided
        if not url:
            # Clean and encode query for Google search
            clean_query = query.replace(' ', '+')
            url = f"https://www.google.com/search?q={clean_query}"
        
        # Try to fetch with lynx
        for attempt in range(self.max_retries):
            try:
                cmd = f'lynx -dump "{url}" 2>/dev/null | head -200'
                result = subprocess.run(
                    cmd, 
                    shell=True, 
                    capture_output=True, 
                    text=True, 
                    timeout=10
                )
                
                if result.stdout:
                    # Cache the result
                    self.cache.set(query, result.stdout, url)
                    return result.stdout
                    
            except subprocess.TimeoutExpired:
                print(f"[Timeout] Attempt {attempt + 1}/{self.max_retries} timed out")
            except Exception as e:
                print(f"[Error] Attempt {attempt + 1}/{self.max_retries}: {e}")
            
            if attempt < self.max_retries - 1:
                time.sleep(self.retry_delay)
        
        return None
    
    def _extract_urls(self, content: str) -> List[str]:
        """Extract URLs from lynx dump output"""
        urls = []
        # Look for numbered links like [1], [2], etc.
        link_pattern = r'\[(\d+)\]([^\[\]]+)'
        
        # Also look for explicit URLs
        url_pattern = r'https?://[^\s\[\]]+\.[^\s\[\]]+'
        
        for match in re.finditer(url_pattern, content):
            url = match.group(0).strip()
            if url not in urls:
                urls.append(url)
        
        return urls[:10]  # Limit to first 10 URLs
    
    def _analyze_content(self, content: str, target_terms: List[str]) -> Dict[str, Any]:
        """Analyze content for relevance to target terms"""
        content_lower = content.lower()
        
        # Count occurrences of target terms
        term_counts = {}
        for term in target_terms:
            term_counts[term] = content_lower.count(term.lower())
        
        # Extract potential useful snippets
        snippets = []
        lines = content.split('\n')
        for line in lines:
            line_lower = line.lower()
            if any(term.lower() in line_lower for term in target_terms):
                snippets.append(line.strip())
        
        return {
            'term_counts': term_counts,
            'total_mentions': sum(term_counts.values()),
            'snippets': snippets[:5],  # Top 5 relevant snippets
            'confidence': min(1.0, sum(term_counts.values()) / 10.0)
        }
    
    def research_with_chain(self, initial_query: str, target_terms: List[str], max_steps: int = 5) -> Dict[str, Any]:
        """Perform research with reasoning chain"""
        print(f"\n[Research Agent] Starting research: {initial_query}")
        print(f"[Target Terms] {', '.join(target_terms)}")
        
        self.reasoning_chain = []
        self.search_history = []
        
        current_query = initial_query
        best_result = None
        best_confidence = 0
        
        for step in range(max_steps):
            print(f"\n[Step {step + 1}] Searching: {current_query[:80]}...")
            
            # Execute search
            content = self._execute_search(current_query)
            
            if not content:
                print(f"[Step {step + 1}] No results found")
                break
            
            # Analyze content
            analysis = self._analyze_content(content, target_terms)
            
            # Create search result
            result = SearchResult(
                query=current_query,
                url="",
                content=content[:500],  # Store first 500 chars
                timestamp=datetime.now().isoformat(),
                reasoning=f"Step {step + 1}: Found {analysis['total_mentions']} mentions"
            )
            self.search_history.append(result)
            
            # Update best result if this is better
            if analysis['confidence'] > best_confidence:
                best_confidence = analysis['confidence']
                best_result = {
                    'query': current_query,
                    'analysis': analysis,
                    'content': content
                }
            
            # Determine next steps
            next_queries = self._generate_next_queries(content, target_terms, analysis)
            
            # Create reasoning step
            reasoning_step = ReasoningStep(
                step_number=step + 1,
                action="web_search",
                query=current_query,
                result_summary=f"Found {analysis['total_mentions']} mentions, confidence: {analysis['confidence']:.2f}",
                next_steps=next_queries,
                confidence=analysis['confidence']
            )
            self.reasoning_chain.append(reasoning_step)
            
            # Check if we have good enough results
            if analysis['confidence'] > 0.7:
                print(f"[Step {step + 1}] High confidence result found!")
                break
            
            # Pick next query
            if next_queries:
                current_query = next_queries[0]
            else:
                print(f"[Step {step + 1}] No more refinements possible")
                break
        
        return {
            'best_result': best_result,
            'reasoning_chain': [asdict(step) for step in self.reasoning_chain],
            'search_history': [asdict(result) for result in self.search_history],
            'total_steps': len(self.reasoning_chain)
        }
    
    def _generate_next_queries(self, content: str, target_terms: List[str], analysis: Dict) -> List[str]:
        """Generate next queries based on current results"""
        next_queries = []
        
        # If we found URLs, try to search specific sites
        urls = self._extract_urls(content)
        if urls:
            # Try searching within promising domains
            for url in urls[:3]:
                if 'reddit' in url or 'wiki' in url or 'fandom' in url:
                    query = f"site:{url} {' '.join(target_terms[:2])}"
                    next_queries.append(query)
        
        # If mentions are low, try different term combinations
        if analysis['total_mentions'] < 5:
            # Try more specific queries
            if len(target_terms) > 2:
                query = f"{target_terms[0]} vs {target_terms[1]} comparison"
                next_queries.append(query)
            
            # Try adding context words
            context_words = ['best', 'strongest', 'ranking', 'comparison', 'analysis']
            for word in context_words[:2]:
                query = f"{word} {' '.join(target_terms[:2])}"
                next_queries.append(query)
        
        return next_queries[:3]  # Return top 3 next queries
    
    def clear_cache(self):
        """Clear expired cache entries"""
        self.cache.clear_expired()
        print("[Cache] Cleared expired entries")

if __name__ == "__main__":
    # Example usage
    agent = ResearchAgent()
    
    # Research LOTR factions
    result = agent.research_with_chain(
        initial_query="best faction lord of the rings middle earth",
        target_terms=["gondor", "rohan", "elves", "dwarves", "mordor"],
        max_steps=3
    )
    
    print("\n[Final Result]")
    if result['best_result']:
        print(f"Best query: {result['best_result']['query']}")
        print(f"Confidence: {result['best_result']['analysis']['confidence']:.2f}")
        print(f"Total mentions: {result['best_result']['analysis']['total_mentions']}")
        print("\nTop snippets:")
        for snippet in result['best_result']['analysis']['snippets']:
            print(f"  - {snippet[:100]}...")