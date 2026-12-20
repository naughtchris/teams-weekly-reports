import html
import json
import pathlib
import re

BASE = pathlib.Path(__file__).parent
MANIFEST_PATH = BASE / "manifest.json"
INDEX_PATH = BASE / "index.html"
SUBJECT_DIRS = ["單週錯題", "國文", "英文", "數學", "社會", "自然"]

WRONG_CSS = """
:root { --bg:#f1f5f9; --card:#ffffff; --text:#1e293b; --muted:#64748b; --border:#e2e8f0; --primary:#2563eb; --wrong-bg:#fee2e2; --wrong-tx:#991b1b; --right-bg:#dcfce7; --right-tx:#166534; }
* { box-sizing:border-box; }
body { font-family:"Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif; background:var(--bg); color:var(--text); line-height:1.65; margin:0; padding:0 16px 32px 16px; }
.toolbar { position:sticky; top:0; z-index:20; background:rgba(255,255,255,0.95); backdrop-filter:blur(6px); border-bottom:1px solid var(--border); padding:12px 16px; margin:0 -16px 20px -16px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; }
.toolbar-title { font-weight:700; font-size:1.05rem; color:#0f172a; }
.toolbar-btns { display:flex; flex-wrap:wrap; gap:8px; }
.btn { padding:7px 14px; border-radius:8px; border:1px solid #cbd5e1; background:#fff; cursor:pointer; font-size:0.88rem; font-weight:600; color:#334155; }
.btn:hover { background:#f8fafc; border-color:var(--primary); color:var(--primary); }
.btn-primary { background:var(--primary); color:#fff; border-color:var(--primary); }
.btn-primary:hover { background:#1d4ed8; color:#fff; }
.container { max-width:900px; margin:0 auto; }
h2.exam-title { font-size:1.15rem; color:#1e40af; background:#dbeafe; padding:10px 16px; border-radius:10px; margin:24px 0 12px 0; }
h3.group-title { font-size:1rem; color:#334155; margin:16px 0 8px 0; padding-left:10px; border-left:4px solid #64748b; }
.passage-box { background:#f8fafc; border:1px solid #cbd5e1; border-radius:10px; padding:14px 16px; margin-bottom:14px; font-size:0.94rem; color:#334155; }
.q-card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px 20px; margin-bottom:14px; box-shadow:0 2px 5px rgba(0,0,0,0.03); }
.q-header { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:8px; }
.q-num { display:inline-block; background:#eff6ff; color:#1d4ed8; font-weight:700; font-size:0.85rem; padding:2px 10px; border-radius:999px; margin-right:6px; }
.q-stem { font-weight:600; font-size:0.98rem; color:#0f172a; }
.q-opts { margin:8px 0 10px 0; padding:10px 14px; background:#f8fafc; border-radius:8px; font-size:0.93rem; }
.q-imgs { display:flex; flex-wrap:wrap; gap:10px; margin:10px 0; }
.q-img { max-width:100%; height:auto; max-height:360px; border:1px solid var(--border); border-radius:8px; background:#fff; padding:4px; }
.q-opt-line { margin:3px 0; }
.ans-box { margin-top:10px; padding:12px 14px; background:#fafafa; border:1px solid #e2e8f0; border-radius:8px; font-size:0.92rem; }
.ans-row { display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-bottom:6px; }
.badge-wrong { background:var(--wrong-bg); color:var(--wrong-tx); padding:2px 8px; border-radius:6px; font-weight:700; font-size:0.86rem; }
.badge-right { background:var(--right-bg); color:var(--right-tx); padding:2px 8px; border-radius:6px; font-weight:700; font-size:0.86rem; }
.ans-exp { color:#475569; margin-top:4px; }
.toggle-one { margin-top:8px; padding:5px 12px; font-size:0.84rem; border-radius:6px; border:1px solid #cbd5e1; background:#fff; cursor:pointer; color:#334155; font-weight:600; }
.toggle-one:hover { background:#eff6ff; border-color:var(--primary); color:var(--primary); }
.is-hidden .ans-box { display:none; }
@media print {
  .toolbar, .toggle-one { display:none !important; }
  body { background:#fff; padding:0; }
  .q-card { box-shadow:none; break-inside:avoid; }
}
"""

WRONG_JS = """
function toggleAll(show) {
  document.querySelectorAll('.q-card').forEach(card => {
    card.classList.toggle('is-hidden', !show);
    const btn = card.querySelector('.toggle-one');
    if (btn) btn.textContent = show ? '🙈 隱藏此題解答' : '👁️ 顯示此題解答';
  });
}
function toggleOne(btn) {
  const card = btn.closest('.q-card');
  const hidden = card.classList.toggle('is-hidden');
  btn.textContent = hidden ? '👁️ 顯示此題解答' : '🙈 隱藏此題解答';
}
"""


def fmt(t: str) -> str:
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def render_wrong_html(md_path: pathlib.Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    title = md_path.stem
    for l in lines:
        if l.startswith("# "):
            title = l[2:].strip()
            break

    out = []
    passage_buf = []
    q_cur = None

    def flush_passage():
        nonlocal passage_buf
        if passage_buf:
            out.append('<div class="passage-box">' + "<br>".join(fmt(p) for p in passage_buf) + "</div>")
            passage_buf = []

    def flush_question():
        nonlocal q_cur
        if not q_cur:
            return
        num = q_cur["num"]
        stem = q_cur["stem"]
        opts = q_cur["opts"]
        student = q_cur["student"]
        correct = q_cur["correct"]
        exp = q_cur["exp"]

        opts_html = ""
        if q_cur.get("imgs"):
            img_tags = []
            for img_u in q_cur["imgs"]:
                if img_u.startswith("http"):
                    img_tags.append(f'<a href="{html.escape(img_u)}" target="_blank" rel="noopener"><img class="q-img" src="{html.escape(img_u)}" alt="附圖" loading="lazy"></a>')
                else:
                    img_tags.append(f'<span class="q-opt-line">{fmt(img_u)}</span>')
            opts_html += '<div class="q-imgs">' + "".join(img_tags) + "</div>"
        if opts:
            # Split inline options like (Ａ)... (Ｂ)... if on one line
            opt_items = []
            for o in opts:
                parts = re.split(r"(?=\([ＡＢＣＤA-D]\))", o)
                for p in parts:
                    p = p.strip()
                    if p:
                        opt_items.append(p)
            opts_html += '<div class="q-opts">' + "".join(f'<div class="q-opt-line">{fmt(x)}</div>' for x in opt_items) + "</div>"

        ans_html = '<div class="ans-box"><div class="ans-row">'
        if student:
            ans_html += f'<span class="badge-wrong">❌ 當初作答：{fmt(student)}</span>'
        if correct:
            ans_html += f'<span class="badge-right">✅ 正確答案：{fmt(correct)}</span>'
        ans_html += "</div>"
        if exp:
            ans_html += f'<div class="ans-exp">💡 <strong>解析：</strong>{fmt(exp)}</div>'
        ans_html += "</div>"

        out.append(
            f'<div class="q-card">'
            f'<div class="q-header"><div class="q-stem"><span class="q-num">{fmt(num)}</span>{fmt(stem)}</div></div>'
            f"{opts_html}{ans_html}"
            f'<button class="toggle-one" onclick="toggleOne(this)">🙈 隱藏此題解答</button>'
            f"</div>"
        )
        q_cur = None

    for raw in lines:
        s = raw.strip()
        if not s or s == "---" or s.startswith("# "):
            continue
        if s.startswith("## "):
            flush_question()
            flush_passage()
            out.append(f'<h2 class="exam-title">{fmt(s[3:])}</h2>')
            continue
        if s.startswith("### "):
            flush_question()
            flush_passage()
            out.append(f'<h3 class="group-title">{fmt(s[4:])}</h3>')
            continue
        if s.startswith("> "):
            flush_question()
            passage_buf.append(s[2:].strip())
            continue

        # New question: "- **第 X 題**：..."
        m_q = re.match(r"^-\s+\*\*(第\s*[^*]+?)\*\*[：:]\s*(.*)$", s)
        if m_q:
            flush_question()
            flush_passage()
            q_cur = {
                "num": m_q.group(1).strip(),
                "stem": m_q.group(2).strip(),
                "imgs": [],
                "opts": [],
                "student": "",
                "correct": "",
                "exp": "",
            }
            # Check if inline student/correct on same line
            if "｜" in q_cur["stem"] and ("**學生" in q_cur["stem"] or "**正確" in q_cur["stem"]):
                parts = q_cur["stem"].split("｜")
                q_cur["stem"] = parts[0].strip()
                for p in parts[1:]:
                    p = p.strip()
                    if p.startswith("**學生"):
                        q_cur["student"] = re.sub(r"^\*\*學生[^*]*\*\*[：:]\s*", "", p)
                    elif p.startswith("**正確"):
                        q_cur["correct"] = re.sub(r"^\*\*正確[^*]*\*\*[：:]\s*", "", p)
            continue

        if q_cur:
            if s.startswith("- 附圖：") or s.startswith("附圖："):
                raw_imgs = re.sub(r"^-?\s*附圖[：:]\s*", "", s)
                for part in raw_imgs.split(" / "):
                    u = part.strip().strip("`").strip()
                    if u:
                        q_cur["imgs"].append(u)
            elif s.startswith("- 選項：") or s.startswith("選項："):
                q_cur["opts"].append(re.sub(r"^-?\s*選項[：:]\s*", "", s))
            elif s.startswith("- **學生作答**") or s.startswith("**學生作答**"):
                parts = s.split("｜")
                for p in parts:
                    p = p.strip().lstrip("- ").strip()
                    if p.startswith("**學生"):
                        q_cur["student"] = re.sub(r"^\*\*學生[^*]*\*\*[：:]\s*", "", p)
                    elif p.startswith("**正確"):
                        q_cur["correct"] = re.sub(r"^\*\*正確[^*]*\*\*[：:]\s*", "", p)
            elif s.startswith("- **解析**") or s.startswith("**解析**"):
                q_cur["exp"] = re.sub(r"^-?\s*\*\*解析\*\*[：:]\s*", "", s)
            elif re.match(r"^-\s+\([ＡＢＣＤA-D]\)", s):
                q_cur["opts"].append(s[2:].strip())
            else:
                q_cur["stem"] += " " + s

    flush_question()
    flush_passage()

    html_doc = (
        f'<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="UTF-8">'
        f'<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        f'<title>{html.escape(title)}</title><style>{WRONG_CSS}</style></head>'
        f'<body><div class="toolbar">'
        f'<div class="toolbar-title">{html.escape(title)}</div>'
        f'<div class="toolbar-btns">'
        f'<button class="btn btn-primary" onclick="toggleAll(false)">🙈 全部遮蔽答案</button>'
        f'<button class="btn" onclick="toggleAll(true)">👁️ 全部顯示答案</button>'
        f'<button class="btn" onclick="window.print()">🖨️ 列印</button>'
        f'</div></div><div class="container">'
        + "\n".join(out)
        + f"</div><script>{WRONG_JS}</script></body></html>"
    )
    out_path = md_path.with_suffix(".html")
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path.name


def build():
    rendered = []
    for d in SUBJECT_DIRS:
        sub_dir = BASE / d
        if sub_dir.exists():
            for md_file in sorted(sub_dir.glob("*_wrong*.md")):
                rendered.append(render_wrong_html(md_file))

    manifest_json = MANIFEST_PATH.read_text(encoding="utf-8")
    manifest = json.loads(manifest_json)
    weeks = manifest.get("weeks", [])

    if INDEX_PATH.exists():
        index_html = INDEX_PATH.read_text(encoding="utf-8")
        pattern = r"const FALLBACK_MANIFEST = \{[\s\S]*?\};\s*(?=\r?\n\s*let manifestData)"
        replacement = f"const FALLBACK_MANIFEST = {manifest_json};"
        new_html, count = re.subn(pattern, replacement, index_html, count=1)
        if count == 1:
            INDEX_PATH.write_text(new_html, encoding="utf-8")
            print(f"Rendered {len(rendered)} wrong HTML(s) and synced manifest.json into index.html ({len(weeks)} week(s)).")
        else:
            print(f"Rendered {len(rendered)} wrong HTML(s), WARNING: Could not find FALLBACK_MANIFEST block in index.html.")


if __name__ == "__main__":
    build()
