"""What the agent can look up. All tools only read, so a manipulated agent can do no harm."""

from langchain.tools import ToolRuntime, tool

from ..knowledge import search_advice as _search_advice
from ..knowledge import similar_reports
from ..links import check_link as _check_link
from ..text import find_links


@tool
def search_advice(situation: str) -> str:
    """Search official Indian advice. Describe the situation in a few English words."""
    return "\n".join(f"- {a['title']}: {a['text']}" for a in _search_advice(situation[:200], 2))


@tool
def check_link(link: str, runtime: ToolRuntime) -> str:
    """Check who a link in the message belongs to. The link is not opened."""
    present = find_links(runtime.state["message"])
    if link not in present:
        return f"That link is not in the message. Links in the message: {present or 'none'}"
    found = _check_link(link)
    return f"Risk {found['risk']}: {' '.join(found['reasons'])}"


@tool
def find_similar_reports(runtime: ToolRuntime) -> str:
    """Find scam messages that other people in India reported and that resemble this one."""
    found = similar_reports(runtime.state["message"])
    if not found:
        return "No similar reported scam was found."
    return "\n".join(f"- reported scam ({r['similarity']:.0%} similar): {r['text'][:200]}"
                     for r in found)


TOOLS = [search_advice, check_link, find_similar_reports]
