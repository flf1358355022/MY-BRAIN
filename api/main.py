"""
MY-BRAIN API
- /api/health        健康检查
- /api/stats         首页统计
- /api/notes         列表（type/project 过滤）
- /api/notes/{path}  读单篇
- /api/archive       AI 对话归档（POST）
- /api/search?q=     全文搜索
- /api/reindex       重建索引
"""
import os
import datetime
import hashlib
from pathlib import Path
from typing import Optional, List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import frontmatter
from slugify import slugify
from meilisearch_python_sdk import AsyncClient

NOTES_DIR = Path(os.getenv("NOTES_DIR", "/notes"))
MEILI_URL = os.getenv("MEILI_URL", "http://meilisearch:7700")
MEILI_KEY = os.getenv("MEILI_MASTER_KEY", "brain-master-key-change-me")
INDEX = "notes"

PARA_MAP = {
    "00-inbox": "inbox",
    "10-daily": "daily",
    "20-projects": "project",
    "30-areas": "area",
    "40-resources": "resource",
    "50-archive": "archive",
    "90-ai-conversations": "ai-chat",
}

app = FastAPI(title="MY-BRAIN API", version="1.0.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)


# ============ helpers ============
def classify(rel: str) -> str:
    seg = rel.split("/")[0]
    return PARA_MAP.get(seg, "other")


def doc_id(rel: str) -> str:
    return hashlib.md5(rel.encode("utf-8")).hexdigest()


def list_notes() -> List[dict]:
    out = []
    if not NOTES_DIR.exists():
        return out
    for md in NOTES_DIR.rglob("*.md"):
        # 跳过模板和隐藏目录
        rel = md.relative_to(NOTES_DIR).as_posix()
        if rel.startswith("_") or "/_" in rel:
            continue
        try:
            post = frontmatter.load(md)
        except Exception:
            continue
        meta = post.metadata or {}
        out.append(
            {
                "id": doc_id(rel),
                "path": rel,
                "title": meta.get("title", md.stem),
                "date": str(meta.get("date", "")),
                "project": meta.get("project", ""),
                "tags": meta.get("tags", []) or [],
                "type": meta.get("type", classify(rel)),
                "summary": (meta.get("summary", "") or "")[:300],
                "content": post.content[:5000],
                "size": md.stat().st_size,
                "mtime": int(md.stat().st_mtime),
            }
        )
    return out


def to_meili_doc(rel: str, fp: Path) -> dict:
    post = frontmatter.load(fp)
    meta = post.metadata or {}
    return {
        "id": doc_id(rel),
        "path": rel,
        "title": meta.get("title", fp.stem),
        "content": post.content[:5000],
        "tags": meta.get("tags", []) or [],
        "project": meta.get("project", "") or "",
        "type": meta.get("type", classify(rel)),
        "summary": (meta.get("summary", "") or "")[:300],
        "date": str(meta.get("date", "")),
        "mtime": int(fp.stat().st_mtime),
    }


async def ensure_index():
    async with AsyncClient(MEILI_URL, MEILI_KEY) as cli:
        try:
            await cli.create_index(INDEX, primary_key="id")
        except Exception:
            pass
        idx = cli.index(INDEX)
        await idx.update_searchable_attributes(
            ["title", "content", "summary", "tags", "project"]
        )
        await idx.update_filterable_attributes(["type", "project", "tags"])
        await idx.update_sortable_attributes(["mtime", "date"])


# ============ models ============
class ArchiveIn(BaseModel):
    title: str
    project: Optional[str] = ""
    tags: List[str] = Field(default_factory=list)
    summary: str = ""
    actions_taken: List[str] = Field(default_factory=list)
    key_insights: List[str] = Field(default_factory=list)
    next_steps: List[str] = Field(default_factory=list)
    raw: Optional[str] = None
    model: Optional[str] = None
    duration_min: Optional[int] = None


# ============ endpoints ============
@app.get("/api/health")
async def health():
    return {
        "ok": True,
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "notes_dir": str(NOTES_DIR),
        "notes_exists": NOTES_DIR.exists(),
    }


@app.get("/api/stats")
async def stats():
    notes = list_notes()
    by_type: dict = {}
    by_project: dict = {}
    tag_count: dict = {}
    for n in notes:
        by_type[n["type"]] = by_type.get(n["type"], 0) + 1
        if n["project"]:
            by_project[n["project"]] = by_project.get(n["project"], 0) + 1
        for t in n["tags"]:
            tag_count[t] = tag_count.get(t, 0) + 1

    today_prefix = datetime.date.today().isoformat()[:7]
    this_month = sum(1 for n in notes if str(n.get("date", "")).startswith(today_prefix))
    today_str = datetime.date.today().isoformat()
    today_added = sum(1 for n in notes if str(n.get("date", "")) == today_str)

    return {
        "total": len(notes),
        "by_type": by_type,
        "by_project": dict(sorted(by_project.items(), key=lambda x: -x[1])[:10]),
        "top_tags": dict(sorted(tag_count.items(), key=lambda x: -x[1])[:30]),
        "this_month": this_month,
        "today": today_added,
    }


@app.get("/api/notes")
async def list_endpoint(
    type: Optional[str] = None,
    project: Optional[str] = None,
    limit: int = 50,
):
    notes = list_notes()
    if type:
        notes = [n for n in notes if n["type"] == type]
    if project:
        notes = [n for n in notes if n["project"] == project]
    notes.sort(key=lambda x: x["mtime"], reverse=True)
    items = [{k: v for k, v in n.items() if k != "content"} for n in notes[:limit]]
    return {"items": items, "total": len(notes)}


@app.get("/api/notes/{path:path}")
async def get_note(path: str):
    target = (NOTES_DIR / path).resolve()
    if not str(target).startswith(str(NOTES_DIR.resolve())) or not target.is_file():
        raise HTTPException(404, "not found")
    post = frontmatter.load(target)
    return {
        "path": path,
        "metadata": post.metadata or {},
        "content": post.content,
    }


@app.post("/api/archive")
async def archive(body: ArchiveIn):
    today = datetime.date.today().isoformat()
    slug = slugify(body.title, allow_unicode=True, max_length=60) or "untitled"
    folder = NOTES_DIR / "90-ai-conversations"
    folder.mkdir(parents=True, exist_ok=True)
    fp = folder / f"{today}-{slug}.md"
    n = 1
    while fp.exists():
        n += 1
        fp = folder / f"{today}-{slug}-{n}.md"

    fm = {
        "title": body.title,
        "date": today,
        "project": body.project or "",
        "tags": body.tags,
        "type": "ai-chat",
    }
    if body.model:
        fm["model"] = body.model
    if body.summary:
        fm["summary"] = body.summary

    parts: List[str] = []
    if body.summary:
        parts.append(f"## 摘要\n\n{body.summary}\n")
    if body.actions_taken:
        parts.append("## 完成的动作\n\n" + "\n".join(f"- {a}" for a in body.actions_taken) + "\n")
    if body.key_insights:
        parts.append("## 关键洞察\n\n" + "\n".join(f"- {i}" for i in body.key_insights) + "\n")
    if body.next_steps:
        parts.append("## 后续待办\n\n" + "\n".join(f"- [ ] {s}" for s in body.next_steps) + "\n")
    if body.raw:
        parts.append("## 完整对话\n\n```\n" + body.raw + "\n```\n")

    post = frontmatter.Post("\n".join(parts), **fm)
    fp.write_text(frontmatter.dumps(post), encoding="utf-8")

    rel = fp.relative_to(NOTES_DIR).as_posix()
    try:
        await ensure_index()
        async with AsyncClient(MEILI_URL, MEILI_KEY) as cli:
            await cli.index(INDEX).add_documents([to_meili_doc(rel, fp)])
    except Exception:
        pass

    return {"ok": True, "path": rel, "size": fp.stat().st_size}


@app.get("/api/search")
async def search(q: str = Query(..., min_length=1), limit: int = 20):
    try:
        async with AsyncClient(MEILI_URL, MEILI_KEY) as cli:
            res = await cli.index(INDEX).search(q, limit=limit)
        return {
            "hits": res.hits,
            "total": getattr(res, "estimated_total_hits", len(res.hits)),
        }
    except Exception as e:
        raise HTTPException(500, f"search failed: {e}")


@app.post("/api/reindex")
async def reindex():
    notes = list_notes()
    await ensure_index()
    async with AsyncClient(MEILI_URL, MEILI_KEY) as cli:
        idx = cli.index(INDEX)
        # 清空旧索引避免脏数据
        try:
            await idx.delete_all_documents()
        except Exception:
            pass
        if notes:
            docs = []
            for n in notes:
                docs.append(
                    {
                        "id": n["id"],
                        "path": n["path"],
                        "title": n["title"],
                        "content": n["content"],
                        "tags": n["tags"],
                        "project": n["project"],
                        "type": n["type"],
                        "summary": n["summary"],
                        "date": n["date"],
                        "mtime": n["mtime"],
                    }
                )
            await idx.add_documents(docs)
    return {"ok": True, "indexed": len(notes)}
