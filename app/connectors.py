"""Multi-source skill connectors for Google Cloud Skill Viewer & Acyclic DAG Studio.

Supports live runtime connections to:
  1. Google Cloud Agent Registry (`agentregistry.googleapis.com/v1alpha`) — Private Enterprise Skills or All.
  2. Gemini Enterprise & Google Cloud Skills Store:
       - `gemini_enterprise`: Official Gemini Enterprise Skills Store (`discoveryengine.googleapis.com` publisher)
       - `google_cloud`: Official Google Cloud Skills Store (`cloud.google.com` publisher)
       - `gemini_engine`: Live Discovery Engine engine attached `skillAgents`
  3. Direct Upload (`.zip` Agent Registry bundle, single `SKILL.md`, or multi-file folder tree).
  4. GitHub / HTTPS URL Import (GitHub `blob`, GitHub `tree` directory, raw `SKILL.md`, or remote `.zip`),
     with strict SSRF protection (HTTPS-only, private/link-local IP blocking, size and timeout caps).
"""

from __future__ import annotations

import base64
import concurrent.futures
import io
import ipaddress
import pathlib
import re
import socket
import urllib.parse
import zipfile
from typing import Any, Callable

AR_BASE = "https://agentregistry.googleapis.com/v1alpha"
DE_BASE = "https://discoveryengine.googleapis.com/v1alpha"
MAX_DOWNLOAD_BYTES = 10_485_760  # 10 MB safety ceiling


def _get_gcp_access_token() -> str:
    import google.auth  # type: ignore
    import google.auth.transport.requests  # type: ignore

    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    creds.refresh(google.auth.transport.requests.Request())
    if not creds.token:
        raise RuntimeError("Failed to mint Google Cloud OAuth access token via ADC.")
    return str(creds.token)


def _extract_zip_payload(zbytes: bytes, fallback_slug: str) -> dict[str, Any] | None:
    """Extracts SKILL.md + inventory + auxiliary UTF-8 files from an in-memory `.zip` archive."""
    extra_files: list[dict[str, str]] = []
    with zipfile.ZipFile(io.BytesIO(zbytes), "r") as zf:
        infos = [zi for zi in zf.infolist() if not zi.is_dir() and "__MACOSX" not in zi.filename]
        md_candidates = [zi for zi in infos if pathlib.PurePosixPath(zi.filename).name.lower() == "skill.md"]
        if not md_candidates:
            return None
        md_info = sorted(md_candidates, key=lambda x: len(x.filename))[0]
        raw = zf.read(md_info.filename).decode("utf-8", errors="replace")
        files_inv = [{"path": zi.filename, "size_bytes": zi.file_size} for zi in infos]
        total_b = sum(f["size_bytes"] for f in files_inv)
        max_b = max((f["size_bytes"] for f in files_inv), default=0)
        max_depth = max((len(pathlib.PurePosixPath(f["path"]).parts) for f in files_inv), default=1)
        skill_filename = pathlib.PurePosixPath(md_info.filename).name
        prefix = pathlib.PurePosixPath(md_info.filename).parent
        for zi in infos:
            if zi.filename == md_info.filename or zi.file_size > 100_000:
                continue
            try:
                rel = (
                    pathlib.PurePosixPath(zi.filename).relative_to(prefix).as_posix()
                    if str(prefix) != "."
                    else zi.filename
                )
                extra_files.append({"path": rel, "content": zf.read(zi.filename).decode("utf-8")})
            except Exception:
                continue
    return {
        "slug_hint": fallback_slug,
        "skill_filename": skill_filename,
        "raw": raw,
        "files_inv": files_inv,
        "total_b": total_b,
        "max_b": max_b,
        "max_depth": max_depth,
        "zip_bytes": len(zbytes),
        "extra_files": extra_files,
    }


def _list_agent_registry_items(
    project: str,
    location: str,
    token: str,
    max_pages: int = 8,
) -> list[dict[str, Any]]:
    import requests  # type: ignore

    headers = {
        "Authorization": f"Bearer {token}",
        "X-Goog-User-Project": project,
    }
    all_items: list[dict[str, Any]] = []
    page_token: str | None = None
    sess = requests.Session()
    sess.headers.update(headers)

    for _ in range(max_pages):
        url = f"{AR_BASE}/projects/{urllib.parse.quote(project)}/locations/{urllib.parse.quote(location)}/skills?pageSize=100"
        if page_token:
            url += f"&pageToken={urllib.parse.quote(page_token)}"
        resp = sess.get(url, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        all_items.extend(payload.get("skills") or [])
        page_token = payload.get("nextPageToken")
        if not page_token:
            break
    return all_items


def _publisher_kind(item: dict[str, Any]) -> str:
    pub = str(item.get("publisher") or "").lower()
    if "discoveryengine.googleapis.com" in pub:
        return "gemini_enterprise"
    if "cloud.google.com" in pub:
        return "google_cloud"
    if not pub or "private" in str(item.get("name") or "").lower():
        return "private"
    return "partner"


def _hydrate_ar_skill_item(
    item: dict[str, Any],
    token: str,
    project: str,
    build_record: Callable[..., dict[str, Any]],
    parse_frontmatter: Callable[[str], tuple[dict[str, Any], str, bool]],
    source_type: str,
    source_label: str,
) -> dict[str, Any] | None:
    import requests  # type: ignore

    default_rev = item.get("defaultRevision")
    if not default_rev:
        return None
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Goog-User-Project": project,
    }
    rev_url = f"{AR_BASE}/{default_rev}"
    rmeta = requests.get(rev_url, headers=headers, timeout=15)
    rmeta.raise_for_status()
    rev_obj = rmeta.json()
    scan_state = rev_obj.get("scanResult", {}).get("scanState", "SCAN_STATE_UNSPECIFIED")

    dl_url = f"{rev_url}?alt=media"
    zresp = requests.get(dl_url, headers=headers, timeout=25)
    zresp.raise_for_status()
    zbytes = zresp.content

    resource_tail = str(item.get("name", "")).split("/")[-1].removeprefix("private-")
    extracted = _extract_zip_payload(zbytes, fallback_slug=resource_tail)
    if not extracted:
        return None

    meta, _, _ = parse_frontmatter(extracted["raw"])
    slug = str(meta.get("name") or item.get("displayName") or resource_tail).strip().lower()
    slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or resource_tail

    rec = build_record(
        slug=slug,
        urn=item.get("skillId") or item.get("name", f"urn:skill:gcp:{slug}"),
        scan_state=scan_state,
        skill_filename=extracted["skill_filename"],
        raw=extracted["raw"],
        files_inv=extracted["files_inv"],
        total_b=extracted["total_b"],
        max_b=extracted["max_b"],
        max_depth=extracted["max_depth"],
        zip_bytes=extracted["zip_bytes"],
        extra_files=extracted["extra_files"],
        state=item.get("state", "STATE_ACTIVE"),
        display_name=item.get("displayName") or meta.get("name", slug),
        override_description=item.get("description") or meta.get("description", ""),
        source_type=source_type,
        source_label=source_label,
    )
    rec["publisher"] = str(item.get("publisher") or "private-enterprise")
    rec["registry_resource"] = str(item.get("name") or "")
    return rec


def fetch_agent_registry_catalog(
    project: str,
    location: str,
    build_record: Callable[..., dict[str, Any]],
    parse_frontmatter: Callable[[str], tuple[dict[str, Any], str, bool]],
    scope: str = "private",
    query: str = "",
    limit: int = 24,
) -> dict[str, Any]:
    """Fetches governed skills from Google Cloud Agent Registry with fast parallel hydration.

    scope:
      - `private`: Private enterprise skills uploaded to this GCP project (`publisher` empty).
      - `gemini_enterprise`: Official Gemini Enterprise Skills Store (`discoveryengine.googleapis.com`).
      - `google_cloud`: Official Google Cloud Skills Store (`cloud.google.com`).
      - `all`: All skills across private + built-in catalogs.
    """
    token = _get_gcp_access_token()
    all_items = _list_agent_registry_items(project=project, location=location, token=token)

    counts = {
        "total": len(all_items),
        "private": sum(1 for x in all_items if _publisher_kind(x) == "private"),
        "gemini_enterprise": sum(1 for x in all_items if _publisher_kind(x) == "gemini_enterprise"),
        "google_cloud": sum(1 for x in all_items if _publisher_kind(x) == "google_cloud"),
    }

    if scope == "private":
        filtered = [x for x in all_items if _publisher_kind(x) == "private"]
        src_type = "agent_registry"
        src_label = f"Agent Registry · {project}"
    elif scope == "gemini_enterprise":
        filtered = [x for x in all_items if _publisher_kind(x) == "gemini_enterprise"]
        src_type = "skills_store"
        src_label = "Skills Store · Gemini Enterprise"
    elif scope == "google_cloud":
        filtered = [x for x in all_items if _publisher_kind(x) == "google_cloud"]
        src_type = "skills_store"
        src_label = "Skills Store · Google Cloud"
    else:
        filtered = list(all_items)
        src_type = "agent_registry"
        src_label = f"Agent Registry (All) · {project}"

    q = query.strip().lower()
    if q:
        filtered = [
            x
            for x in filtered
            if q in str(x.get("displayName", "")).lower()
            or q in str(x.get("name", "")).lower()
            or q in str(x.get("description", "")).lower()
        ]

    # Sort deterministic by displayName / name and cap at `limit`
    filtered.sort(key=lambda x: str(x.get("displayName") or x.get("name") or "").lower())
    matched_total = len(filtered)
    batch = filtered[: max(1, min(int(limit or 24), 80))]

    skills: list[dict[str, Any]] = []
    errors: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        fut_map = {
            pool.submit(
                _hydrate_ar_skill_item,
                item,
                token,
                project,
                build_record,
                parse_frontmatter,
                src_type,
                src_label,
            ): item.get("displayName") or item.get("name", "unknown")
            for item in batch
        }
        for fut in concurrent.futures.as_completed(fut_map):
            lbl = fut_map[fut]
            try:
                rec = fut.result()
                if rec:
                    skills.append(rec)
            except Exception as exc:
                errors.append(f"{lbl}: {exc}")

    skills.sort(key=lambda s: s["id"])
    return {
        "skills": skills,
        "source_type": src_type,
        "source_label": src_label,
        "matched_total": matched_total,
        "catalog_counts": counts,
        "errors": errors[:5],
    }


def fetch_gemini_engine_attached_skills(
    project: str,
    location: str,
    engine_id: str,
    build_record: Callable[..., dict[str, Any]],
    parse_frontmatter: Callable[[str], tuple[dict[str, Any], str, bool]],
    query: str = "",
    limit: int = 30,
) -> dict[str, Any]:
    """Queries a Gemini Enterprise Discovery Engine app to load skills attached to its agents."""
    import requests  # type: ignore

    token = _get_gcp_access_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "X-Goog-User-Project": project,
    }
    agents_url = (
        f"{DE_BASE}/projects/{urllib.parse.quote(project)}/locations/{urllib.parse.quote(location)}"
        f"/collections/default_collection/engines/{urllib.parse.quote(engine_id)}"
        f"/assistants/default_assistant/agents?pageSize=100"
    )
    resp = requests.get(agents_url, headers=headers, timeout=20)
    resp.raise_for_status()
    agents = resp.json().get("agents") or []

    # Collect referenced Agent Registry skill resource IDs across all agents in the engine
    skill_tails: set[str] = set()
    for ag in agents:
        raw_blob = str(ag)
        for m in re.finditer(r"projects/[^/\"'\s]+/locations/[^/\"'\s]+/skills/([A-Za-z0-9._-]+)", raw_blob):
            skill_tails.add(m.group(1))

    all_ar = _list_agent_registry_items(project=project, location=location, token=token)
    if skill_tails:
        matched = [x for x in all_ar if str(x.get("name", "")).split("/")[-1] in skill_tails]
    else:
        # Fallback to Gemini Enterprise Skills Store publisher if engine has no explicit skillAgents array yet
        matched = [x for x in all_ar if _publisher_kind(x) in ("private", "gemini_enterprise")]

    q = query.strip().lower()
    if q:
        matched = [
            x
            for x in matched
            if q in str(x.get("displayName", "")).lower()
            or q in str(x.get("name", "")).lower()
            or q in str(x.get("description", "")).lower()
        ]
    matched.sort(key=lambda x: str(x.get("displayName") or x.get("name") or "").lower())
    batch = matched[: max(1, min(int(limit or 30), 80))]

    src_label = f"Skills Store · {engine_id}"
    skills: list[dict[str, Any]] = []
    errors: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        fut_map = {
            pool.submit(
                _hydrate_ar_skill_item,
                item,
                token,
                project,
                build_record,
                parse_frontmatter,
                "skills_store",
                src_label,
            ): item.get("displayName") or item.get("name", "unknown")
            for item in batch
        }
        for fut in concurrent.futures.as_completed(fut_map):
            lbl = fut_map[fut]
            try:
                rec = fut.result()
                if rec:
                    skills.append(rec)
            except Exception as exc:
                errors.append(f"{lbl}: {exc}")

    skills.sort(key=lambda s: s["id"])
    return {
        "skills": skills,
        "source_type": "skills_store",
        "source_label": src_label,
        "matched_total": len(matched),
        "engine_agents_scanned": len(agents),
        "errors": errors[:5],
    }


def ingest_uploaded_payload(
    payload: dict[str, Any],
    build_record: Callable[..., dict[str, Any]],
    parse_frontmatter: Callable[[str], tuple[dict[str, Any], str, bool]],
) -> list[dict[str, Any]]:
    """Ingests uploaded `.zip` archive (base64), single `SKILL.md`, or multi-file folder bundle."""
    records: list[dict[str, Any]] = []
    filename = str(payload.get("filename") or "uploaded-skill").strip()

    # Case 1: Base64 ZIP archive
    if payload.get("zip_base64"):
        raw_b64 = str(payload["zip_base64"]).strip()
        if "," in raw_b64 and raw_b64.startswith("data:"):
            raw_b64 = raw_b64.split(",", 1)[1]
        zbytes = base64.b64decode(raw_b64)
        if len(zbytes) > MAX_DOWNLOAD_BYTES:
            raise ValueError("Uploaded ZIP exceeds maximum size limit (10 MB).")
        stem = pathlib.PurePosixPath(filename).stem
        extracted = _extract_zip_payload(zbytes, fallback_slug=stem)
        if not extracted:
            raise ValueError("No `SKILL.md` file found inside the uploaded `.zip` archive.")
        meta, _, _ = parse_frontmatter(extracted["raw"])
        slug = str(meta.get("name") or stem or "uploaded-skill").strip().lower()
        slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or "uploaded-skill"
        records.append(
            build_record(
                slug=slug,
                urn=f"urn:skill:upload:zip:{slug}",
                scan_state="UPLOADED_ZIP",
                skill_filename=extracted["skill_filename"],
                raw=extracted["raw"],
                files_inv=extracted["files_inv"],
                total_b=extracted["total_b"],
                max_b=extracted["max_b"],
                max_depth=extracted["max_depth"],
                zip_bytes=extracted["zip_bytes"],
                extra_files=extracted["extra_files"],
                source_type="upload",
                source_label=f"Upload · {filename}",
            )
        )
        return records

    # Case 2: Multi-file folder upload (`files: [{path, content}]`) — supports multiple skills in one folder!
    if isinstance(payload.get("files"), list) and payload["files"]:
        grouped: dict[str, list[dict[str, str]]] = {}
        for item in payload["files"]:
            rel = str(item.get("path") or "").replace("\\", "/").strip().lstrip("/")
            content = str(item.get("content") or "")
            if not rel:
                continue
            parts = pathlib.PurePosixPath(rel).parts
            if len(parts) >= 2 and parts[-1].lower() == "skill.md":
                grouped.setdefault(str(pathlib.PurePosixPath(*parts[:-1])), [])

        # Attach every file to its matching skill root directory
        if not grouped:
            # Flat bundle with a single SKILL.md at root
            grouped[""] = []
        for item in payload["files"]:
            rel = str(item.get("path") or "").replace("\\", "/").strip().lstrip("/")
            content = str(item.get("content") or "")
            if not rel:
                continue
            matched_root = None
            for root in sorted(grouped.keys(), key=len, reverse=True):
                if root == "" or rel == root or rel.startswith(root + "/"):
                    matched_root = root
                    break
            if matched_root is not None:
                sub_rel = rel[len(matched_root) :].lstrip("/") if matched_root else rel
                grouped[matched_root].append({"path": sub_rel, "content": content})

        for root, flist in sorted(grouped.items()):
            md_item = next((f for f in flist if pathlib.PurePosixPath(f["path"]).name.lower() == "skill.md"), None)
            if not md_item:
                continue
            raw_md = md_item["content"]
            meta, _, _ = parse_frontmatter(raw_md)
            folder_hint = pathlib.PurePosixPath(root).name if root else pathlib.PurePosixPath(filename).stem
            slug = str(meta.get("name") or folder_hint or "uploaded-skill").strip().lower()
            slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or "uploaded-skill"
            files_inv = [{"path": f["path"], "size_bytes": len(f["content"].encode("utf-8"))} for f in flist]
            extra_files = [f for f in flist if f["path"].lower() != "skill.md"]
            total_b = sum(f["size_bytes"] for f in files_inv)
            max_b = max((f["size_bytes"] for f in files_inv), default=0)
            max_depth = max((len(pathlib.PurePosixPath(f["path"]).parts) for f in files_inv), default=1)
            records.append(
                build_record(
                    slug=slug,
                    urn=f"urn:skill:upload:folder:{slug}",
                    scan_state="UPLOADED_FOLDER",
                    skill_filename=pathlib.PurePosixPath(md_item["path"]).name,
                    raw=raw_md,
                    files_inv=files_inv,
                    total_b=total_b,
                    max_b=max_b,
                    max_depth=max_depth,
                    extra_files=extra_files,
                    source_type="upload",
                    source_label=f"Local Folder · {folder_hint or slug}",
                )
            )
        if not records:
            raise ValueError("No `SKILL.md` files found in the uploaded folder.")
        return records

    # Case 3: Single raw Markdown (`raw_markdown`)
    raw_md = str(payload.get("raw_markdown") or "").strip()
    if not raw_md:
        raise ValueError("Provide a `.zip` file, a folder containing `SKILL.md`, or non-empty Markdown content.")
    meta, _, _ = parse_frontmatter(raw_md)
    slug = str(meta.get("name") or pathlib.PurePosixPath(filename).stem or "uploaded-skill").strip().lower()
    slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or "uploaded-skill"
    raw_bytes = raw_md.encode("utf-8")
    records.append(
        build_record(
            slug=slug,
            urn=f"urn:skill:upload:md:{slug}",
            scan_state="UPLOADED_MD",
            skill_filename="SKILL.md",
            raw=raw_md,
            files_inv=[{"path": "SKILL.md", "size_bytes": len(raw_bytes)}],
            total_b=len(raw_bytes),
            max_b=len(raw_bytes),
            max_depth=1,
            source_type="upload",
            source_label=f"Upload · {filename}",
        )
    )
    return records


def _validate_safe_https_url(raw_url: str) -> str:
    """Blocks non-HTTPS URLs and private/loopback/link-local/metadata IPs (SSRF protection)."""
    url = raw_url.strip()
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only public `https://` URLs are allowed for remote skill import.")
    host = parsed.hostname.lower()
    if host in ("localhost", "metadata.google.internal", "metadata"):
        raise ValueError(f"Disallowed host for remote import: '{host}'.")
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve hostname '{host}': {exc}") from exc
    for info in infos:
        ip_str = info[4][0]
        ip_obj = ipaddress.ip_address(ip_str)
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved or ip_obj.is_multicast:
            raise ValueError(f"Blocked non-public IP address ({ip_str}) for host '{host}'.")
    return url


def _normalize_github_url(url: str) -> tuple[str, dict[str, str] | None]:
    """Converts GitHub `blob` URLs to `raw.githubusercontent.com`, or detects GitHub `tree`/repo URLs."""
    m_blob = re.match(r"^https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)$", url)
    if m_blob:
        owner, repo, branch, path = m_blob.groups()
        return f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{path}", None

    m_tree = re.match(r"^https://github\.com/([^/]+)/([^/]+)(?:/tree/([^/]+)(?:/(.*))?)?/?$", url)
    if m_tree:
        owner, repo, branch, subpath = m_tree.groups()
        return url, {"owner": owner, "repo": repo, "branch": branch or "main", "path": (subpath or "").strip("/")}

    return url, None


def import_skills_from_url(
    raw_url: str,
    build_record: Callable[..., dict[str, Any]],
    parse_frontmatter: Callable[[str], tuple[dict[str, Any], str, bool]],
    limit: int = 12,
) -> list[dict[str, Any]]:
    """Imports one or more skills from a GitHub URL, raw `SKILL.md` URL, or remote `.zip` URL."""
    import requests  # type: ignore

    url = _validate_safe_https_url(raw_url)
    norm_url, gh_tree = _normalize_github_url(url)
    _validate_safe_https_url(norm_url)

    # GitHub repository / directory discovery via GitHub Contents API
    if gh_tree is not None:
        owner, repo, branch, subpath = gh_tree["owner"], gh_tree["repo"], gh_tree["branch"], gh_tree["path"]
        api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{subpath}?ref={urllib.parse.quote(branch)}"
        _validate_safe_https_url(api_url)
        r = requests.get(api_url, headers={"Accept": "application/vnd.github+json", "User-Agent": "google-cloud-skill-viewer"}, timeout=15)
        r.raise_for_status()
        entries = r.json()
        if isinstance(entries, dict):
            entries = [entries]
        md_urls: list[tuple[str, str]] = []
        for entry in entries:
            etype = entry.get("type")
            ename = str(entry.get("name") or "")
            if etype == "file" and ename.lower() == "skill.md" and entry.get("download_url"):
                md_urls.append((pathlib.PurePosixPath(subpath).name or repo, str(entry["download_url"])))
            elif etype == "dir" and len(md_urls) < limit:
                cand_raw = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{entry['path']}/SKILL.md"
                md_urls.append((ename, cand_raw))

        records: list[dict[str, Any]] = []
        for slug_hint, dl_url in md_urls[:limit]:
            try:
                _validate_safe_https_url(dl_url)
                rr = requests.get(dl_url, timeout=12)
                if not rr.ok:
                    continue
                raw_md = rr.text
                meta, _, _ = parse_frontmatter(raw_md)
                slug = str(meta.get("name") or slug_hint).strip().lower()
                slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or slug_hint
                rb = raw_md.encode("utf-8")
                records.append(
                    build_record(
                        slug=slug,
                        urn=f"urn:skill:github:{owner}/{repo}:{slug}",
                        scan_state="GITHUB_IMPORT",
                        skill_filename="SKILL.md",
                        raw=raw_md,
                        files_inv=[{"path": "SKILL.md", "size_bytes": len(rb)}],
                        total_b=len(rb),
                        max_b=len(rb),
                        max_depth=1,
                        source_type="github",
                        source_label=f"GitHub · {owner}/{repo}",
                    )
                )
            except Exception:
                continue
        if not records:
            raise ValueError(f"No `SKILL.md` files found in GitHub repository path `{owner}/{repo}/{subpath}`.")
        return records

    # Direct raw SKILL.md or .zip URL
    resp = requests.get(norm_url, headers={"User-Agent": "google-cloud-skill-viewer"}, timeout=20, stream=True)
    resp.raise_for_status()
    chunks: list[bytes] = []
    total = 0
    for chunk in resp.iter_content(chunk_size=65536):
        total += len(chunk)
        if total > MAX_DOWNLOAD_BYTES:
            raise ValueError("Remote skill download exceeded 10 MB size ceiling.")
        chunks.append(chunk)
    content = b"".join(chunks)

    parsed_path = pathlib.PurePosixPath(urllib.parse.urlsplit(norm_url).path)
    host_lbl = urllib.parse.urlsplit(norm_url).hostname or "url"
    src_type = "github" if "github" in host_lbl else "upload"
    src_label = f"GitHub · {host_lbl}" if src_type == "github" else f"URL · {host_lbl}"

    if parsed_path.suffix.lower() == ".zip" or content[:4] == b"PK\x03\x04":
        extracted = _extract_zip_payload(content, fallback_slug=parsed_path.stem or "remote-skill")
        if not extracted:
            raise ValueError("Remote `.zip` archive does not contain a `SKILL.md` file.")
        meta, _, _ = parse_frontmatter(extracted["raw"])
        slug = str(meta.get("name") or parsed_path.stem or "remote-skill").strip().lower()
        slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or "remote-skill"
        return [
            build_record(
                slug=slug,
                urn=f"urn:skill:url:zip:{slug}",
                scan_state="URL_ZIP",
                skill_filename=extracted["skill_filename"],
                raw=extracted["raw"],
                files_inv=extracted["files_inv"],
                total_b=extracted["total_b"],
                max_b=extracted["max_b"],
                max_depth=extracted["max_depth"],
                zip_bytes=extracted["zip_bytes"],
                extra_files=extracted["extra_files"],
                source_type=src_type,
                source_label=src_label,
            )
        ]

    raw_md = content.decode("utf-8", errors="replace")
    meta, _, _ = parse_frontmatter(raw_md)
    fallback = parsed_path.parent.name if parsed_path.name.lower() == "skill.md" else parsed_path.stem
    slug = str(meta.get("name") or fallback or "remote-skill").strip().lower()
    slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or "remote-skill"
    rb = raw_md.encode("utf-8")
    return [
        build_record(
            slug=slug,
            urn=f"urn:skill:url:md:{slug}",
            scan_state="URL_IMPORT",
            skill_filename="SKILL.md",
            raw=raw_md,
            files_inv=[{"path": "SKILL.md", "size_bytes": len(rb)}],
            total_b=len(rb),
            max_b=len(rb),
            max_depth=1,
            source_type=src_type,
            source_label=src_label,
        )
    ]
