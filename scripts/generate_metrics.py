#!/usr/bin/env python3
"""Generate self-hosted GitHub Stats and Top Languages SVG cards for aqwa1337."""

from __future__ import annotations

import html
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ.get("GH_USER", "aqwa1337")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

LANG_COLORS = {
    "C++": "#f34b7d",
    "C": "#555555",
    "Rust": "#dea584",
    "C#": "#178600",
    "Go": "#00ADD8",
    "Python": "#3572A5",
    "Assembly": "#6E4C13",
    "CMake": "#DA3434",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#7c3aed",
    "Lua": "#000080",
    "Shell": "#89e051",
    "PowerShell": "#012456",
}


def gh_get(path: str):
    url = f"https://api.github.com{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USER}-profile-metrics",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fmt_bytes(n: int) -> str:
    if n >= 1024 * 1024:
        return f"{n / (1024 * 1024):.1f} MB"
    if n >= 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n} B"


def build_stats_svg(user_info: dict, repos: list[dict], total_lang_bytes: int) -> str:
    pub_repos = int(user_info.get("public_repos", len(repos)))
    followers = int(user_info.get("followers", 0))
    stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    created = str(user_info.get("created_at", "2023"))[:4]
    code_vol = fmt_bytes(total_lang_bytes)

    rows = [
        ("Public Repositories", str(pub_repos), "M3 5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5z"),
        ("Indexed Source Code", code_vol, "M16 18l6-6-6-6M8 6l-6 6 6 6"),
        ("Total Stars Earned", str(stars), "M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"),
        ("Followers", str(followers), "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z"),
        ("Active Since", created, "M12 8v4l3 3m6-3a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"),
    ]

    row_svg = []
    for idx, (label, val, icon_d) in enumerate(rows):
        y = 66 + idx * 25
        row_svg.append(
            f'<g transform="translate(24,{y - 11})">'
            f'<path d="{icon_d}" fill="none" stroke="#a78bfa" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" transform="scale(0.66)"/>'
            f'</g>'
            f'<text x="48" y="{y}" fill="#c9d1d9" font-size="13" font-family="\'JetBrains Mono\',Consolas,monospace">{html.escape(label)}</text>'
            f'<text x="305" y="{y}" fill="#ffffff" font-size="13" font-weight="700" text-anchor="end" font-family="\'JetBrains Mono\',Consolas,monospace">{html.escape(val)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="445" height="205" viewBox="0 0 445 205" role="img" aria-label="{html.escape(USER)} GitHub Stats">
  <defs>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#a78bfa"/>
      <stop offset="100%" stop-color="#7c3aed"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="444" height="204" rx="14" fill="#0d1117" stroke="#21262d"/>
  <text x="24" y="34" fill="#a78bfa" font-size="16" font-weight="700" font-family="'JetBrains Mono',Consolas,monospace">{html.escape(USER)} // GitHub Metrics</text>
  <line x1="24" y1="46" x2="421" y2="46" stroke="#1b2030"/>
  {''.join(row_svg)}
  <g transform="translate(374,118)">
    <circle cx="0" cy="0" r="38" fill="none" stroke="#1d2233" stroke-width="6"/>
    <circle cx="0" cy="0" r="38" fill="none" stroke="url(#accentGrad)" stroke-width="6" stroke-dasharray="205 240" stroke-linecap="round" transform="rotate(-90)"/>
    <text x="0" y="-2" fill="#ffffff" font-size="15" font-weight="700" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace">C++20</text>
    <text x="0" y="14" fill="#8b949e" font-size="10" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace">x64/ARM</text>
  </g>
</svg>
"""


def build_langs_svg(lang_totals: dict[str, int]) -> str:
    items = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)[:6]
    total = sum(v for _, v in items) or 1

    bar_x = 24.0
    bar_w = 397.0
    segs = []
    cur_x = bar_x
    for name, count in items:
        w = max(3.0, (count / total) * bar_w)
        if cur_x + w > bar_x + bar_w:
            w = max(0.0, bar_x + bar_w - cur_x)
        color = LANG_COLORS.get(name, "#8b949e")
        segs.append(f'<rect x="{cur_x:.2f}" y="58" width="{w:.2f}" height="12" fill="{color}"/>')
        cur_x += w

    legend = []
    for idx, (name, count) in enumerate(items):
        col = idx % 2
        row = idx // 2
        lx = 24 + col * 204
        ly = 104 + row * 30
        pct = (count / total) * 100.0
        color = LANG_COLORS.get(name, "#8b949e")
        legend.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="#e6edf3" font-size="13" font-weight="600" font-family="\'JetBrains Mono\',Consolas,monospace">{html.escape(name)}</text>'
            f'<text x="{lx + 184}" y="{ly}" fill="#8b949e" font-size="12" text-anchor="end" font-family="\'JetBrains Mono\',Consolas,monospace">{pct:.1f}%</text>'
        )

    if not items:
        legend.append('<text x="24" y="110" fill="#8b949e" font-size="13" font-family="monospace">No public code indexed yet</text>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="445" height="205" viewBox="0 0 445 205" role="img" aria-label="Top Languages">
  <defs>
    <clipPath id="barClip">
      <rect x="24" y="58" width="397" height="12" rx="6"/>
    </clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="444" height="204" rx="14" fill="#0d1117" stroke="#21262d"/>
  <text x="24" y="34" fill="#a78bfa" font-size="16" font-weight="700" font-family="'JetBrains Mono',Consolas,monospace">Most Used Languages</text>
  <line x1="24" y1="46" x2="421" y2="46" stroke="#1b2030"/>
  <rect x="24" y="58" width="397" height="12" rx="6" fill="#161b22"/>
  <g clip-path="url(#barClip)">{''.join(segs)}</g>
  {''.join(legend)}
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "assets"
    out_dir.mkdir(parents=True, exist_ok=True)

    user_info = gh_get(f"/users/{USER}")
    repos = gh_get(f"/users/{USER}/repos?per_page=100&type=owner")
    own_repos = [r for r in repos if not r.get("fork")]

    lang_totals: dict[str, int] = {}
    for r in own_repos:
        name = r["name"]
        if name.lower() == USER.lower():
            continue
        langs = gh_get(f"/repos/{USER}/{name}/languages")
        for lang, nbytes in langs.items():
            lang_totals[lang] = lang_totals.get(lang, 0) + int(nbytes)

    total_bytes = sum(lang_totals.values())
    (out_dir / "github-stats.svg").write_text(build_stats_svg(user_info, own_repos, total_bytes), encoding="utf-8")
    (out_dir / "top-langs.svg").write_text(build_langs_svg(lang_totals), encoding="utf-8")
    print(f"Generated assets/github-stats.svg and assets/top-langs.svg ({len(own_repos)} repos, {total_bytes} bytes)")


if __name__ == "__main__":
    main()
