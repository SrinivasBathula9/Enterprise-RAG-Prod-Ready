from langchain_core.tools import tool
from app.ingestion.vector_store import vector_store
from langchain_huggingface import HuggingFaceEmbeddings
import asyncio
import httpx
from html.parser import HTMLParser

# Global Singleton for Embeddings - Loaded once at startup for speed
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

@tool
def retrieve_documents(query: str, tenant_id: str):
    """
    Search for relevant documents in the knowledge base.
    Use this tool whenever you need to answer questions based on uploaded documents.
    """
    query_vector = embeddings.embed_query(query)
    
    results = vector_store.search(
        collection_name="enterprise_rag_docs",
        vector=query_vector,
        tenant_id=tenant_id,
        limit=5
    )
    
    return "\n\n".join([res.payload["content"] for res in results])


class DDGLiteParser(HTMLParser):
    """Simple HTML parser to extract result snippets from DuckDuckGo Lite."""
    def __init__(self):
        super().__init__()
        self._in_snippet = False
        self._in_result_link = False
        self.snippets = []
        self.titles = []
        self._current_text = []
        self._tag_stack = []

    def handle_starttag(self, tag, attrs):
        self._tag_stack.append(tag)
        attrs_dict = dict(attrs)
        cls = attrs_dict.get("class", "")
        if tag == "a" and "result-link" in cls:
            self._in_result_link = True
            self._current_text = []
        if tag == "td" and "result-snippet" in cls:
            self._in_snippet = True
            self._current_text = []

    def handle_endtag(self, tag):
        if self._tag_stack and self._tag_stack[-1] == tag:
            self._tag_stack.pop()
        if tag == "a" and self._in_result_link:
            self._in_result_link = False
            title = " ".join(self._current_text).strip()
            if title:
                self.titles.append(title)
            self._current_text = []
        if tag == "td" and self._in_snippet:
            self._in_snippet = False
            snippet = " ".join(self._current_text).strip()
            if snippet:
                self.snippets.append(snippet)
            self._current_text = []

    def handle_data(self, data):
        if self._in_result_link or self._in_snippet:
            self._current_text.append(data.strip())


async def _search_duckduckgo(query: str) -> str:
    """
    Direct async HTTPX search against DuckDuckGo Lite with proper HTML parsing.
    Falls back to a brief Gemini-generated response if results are empty.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Accept-Language": "en-US,en;q=0.9",
    }
    params = {"q": query, "kl": "us-en"}

    async with httpx.AsyncClient(timeout=httpx.Timeout(8.0, connect=3.0)) as client:
        resp = await client.get(
            "https://lite.duckduckgo.com/lite/",
            params=params,
            headers=headers,
            follow_redirects=True
        )
        resp.raise_for_status()

    parser = DDGLiteParser()
    parser.feed(resp.text)
    
    results = []
    for i, snippet in enumerate(parser.snippets[:5]):
        title = parser.titles[i] if i < len(parser.titles) else ""
        results.append(f"**{title}**\n{snippet}" if title else snippet)
    
    combined = "\n\n".join(results) if results else ""
    
    if len(combined.strip()) < 50:
        # Fallback: respond from LLM's internal knowledge
        return (
            f"Live search returned limited results for '{query}'. "
            "Please answer this question using your internal knowledge and clearly state that "
            "this information may not reflect the very latest updates."
        )
    
    return combined


@tool
async def web_search(query: str):
    """
    Search the web for real-time information or 2024+ events.
    Uses fast async HTTP with 8s timeout. Cannot hang.
    """
    print(f"--- [TURBO SEARCH] Query: {query} ---")
    try:
        result = await _search_duckduckgo(query)
        print(f"--- [SEARCH OK] {len(result)} chars ---")
        return result
    except httpx.TimeoutException:
        print("--- [TIMEOUT] Search hit 8s limit ---")
        return (
            f"Web search timed out for '{query}'. "
            "Please provide the best available answer from your internal knowledge."
        )
    except httpx.HTTPError as e:
        print(f"--- [HTTP ERROR] {str(e)} ---")
        return (
            f"Web search unavailable. Please answer '{query}' using internal knowledge."
        )
    except Exception as e:
        print(f"--- [ERROR] {str(e)} ---")
        return f"Search error: {str(e)}"

tools = [retrieve_documents, web_search]
