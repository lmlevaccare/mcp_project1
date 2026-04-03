import arxiv
import json
import os
import re
import sys
from typing import List
from mcp.server.fastmcp import FastMCP




PAPER_DIR = "papers"
mcp = FastMCP("research")

def safe_folder_name(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^\w\s-]", "", value)
    value = re.sub(r"[-\s]+", "_", value)
    return value

@mcp.tool()
def search_papers(topic: str, max_results: int = 5) -> List[str]:
    client = arxiv.Client()
    search = arxiv.Search(
        query=topic,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance
    )

    path = os.path.join(PAPER_DIR, safe_folder_name(topic))
    os.makedirs(path, exist_ok=True)
    file_path = os.path.join(path, "papers_info.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            papers_info = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        papers_info = {}

    paper_ids = []
    for paper in client.results(search):
        pid = paper.get_short_id()
        paper_ids.append(pid)
        papers_info[pid] = {
            "title": paper.title,
            "authors": [a.name for a in paper.authors],
            "summary": paper.summary,
            "pdf_url": paper.pdf_url,
            "published": str(paper.published.date())
        }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(papers_info, f, indent=2)

    print(f"Saved results to {file_path}", file=sys.stderr)
    return paper_ids

@mcp.tool()
def extract_info(paper_id: str) -> str:
    if not os.path.exists(PAPER_DIR):
        return "No papers have been saved yet."

    for item in os.listdir(PAPER_DIR):
        item_path = os.path.join(PAPER_DIR, item)
        if os.path.isdir(item_path):
            file_path = os.path.join(item_path, "papers_info.json")
            if os.path.isfile(file_path):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        papers_info = json.load(f)
                    if paper_id in papers_info:
                        return json.dumps(papers_info[paper_id], indent=2)
                except (FileNotFoundError, json.JSONDecodeError):
                    continue

    return f"No saved information found for paper {paper_id}."

    

if __name__ == "__main__":
    mcp.run(transport="stdio")