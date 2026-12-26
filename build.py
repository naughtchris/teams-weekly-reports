import html
import json
import pathlib
import re

BASE = pathlib.Path(__file__).parent
MANIFEST_PATH = BASE / "manifest.json"
INDEX_PATH = BASE / "index.html"
SUBJECT_DIRS = ["單週錯題", "國文", "英文", "數學", "社會", "自然"]
HANDOUT_DIRS = ["國文", "英文", "數學", "社會", "自然"]

WRONG_CSS = """
:root { --bg:#f8fafc; --card:#ffffff; --text:#0f172a; --muted:#64748b; --border:rgba(15,23,42,0.08); --primary:#3b5bdb; --wrong-bg:#fef2f2; --wrong-tx:#b91c1c; --right-bg:#f0fdf4; --right-tx:#15803d; }
body.warm-mode { --bg:#f4efe6; --card:#fcfaf5; --border:rgba(92,74,52,0.12); }
body.warm-mode .toolbar { background:rgba(252,250,245,0.92); }
body.warm-mode .passage-box, body.warm-mode .q-opts, body.warm-mode .ans-box { background:#f7f2e8; }
* { box-sizing:border-box; }
body { font-family:"Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif; background:var(--bg); color:var(--text); line-height:1.72; margin:0; padding:0 20px 36px 20px; -webkit-font-smoothing:antialiased; }
.toolbar { position:sticky; top:0; z-index:20; background:rgba(255,255,255,0.92); backdrop-filter:blur(10px); border-bottom:1px solid var(--border); padding:12px 20px; margin:0 -20px 22px -20px; }
.toolbar-top { max-width:880px; margin:0 auto; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; }
.toolbar-title { font-weight:700; font-size:1.02rem; color:#0f172a; }
.toolbar-btns { display:flex; flex-wrap:wrap; gap:6px; }
.progress-wrap { max-width:880px; margin:10px auto 0 auto; display:flex; align-items:center; gap:10px; font-size:0.8rem; color:var(--muted); font-weight:600; }
.progress-track { flex:1; height:6px; background:#e2e8f0; border-radius:999px; overflow:hidden; }
.progress-fill { height:100%; width:0%; background:linear-gradient(90deg,#3b5bdb,#10b981); border-radius:999px; transition:width 0.25s ease; }
.celebrate-banner { display:none; max-width:880px; margin:10px auto 0 auto; padding:10px 16px; background:#dcfce7; color:#15803d; border:1px solid #86efac; border-radius:10px; font-weight:700; font-size:0.9rem; text-align:center; }
.btn { padding:6px 12px; border-radius:8px; border:1px solid rgba(15,23,42,0.14); background:#fff; cursor:pointer; font-size:0.82rem; font-weight:600; color:#334155; font-family:inherit; transition:all 0.15s; }
.btn:hover { background:#eef2ff; border-color:var(--primary); color:var(--primary); }
.btn.active { background:#eef2ff; border-color:var(--primary); color:var(--primary); }
.btn-primary { background:var(--primary); color:#fff; border-color:var(--primary); }
.btn-primary:hover { background:#364fc7; color:#fff; }
.container { max-width:880px; margin:0 auto; }
h2.exam-title { font-size:1.08rem; color:#1e293b; background:#eef2ff; border-left:4px solid var(--primary); padding:10px 16px; border-radius:0 10px 10px 0; margin:28px 0 14px 0; }
h3.group-title { font-size:0.96rem; color:#334155; margin:18px 0 8px 0; padding-left:10px; border-left:3px solid #94a3b8; }
.passage-box { background:#fff; border:1px solid var(--border); border-left:4px solid #cbd5e1; border-radius:10px; padding:16px 18px; margin-bottom:14px; font-size:0.94rem; color:#334155; box-shadow:0 1px 2px rgba(15,23,42,0.03); }
.q-card { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:18px 22px; margin-bottom:14px; box-shadow:0 2px 8px rgba(15,23,42,0.03); transition:border-color 0.2s, opacity 0.2s; }
.q-card.mastered { border-color:#86efac; background:#fcfffd; }
.q-card.filtered-out { display:none !important; }
.q-header { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:10px; }
.q-num { display:inline-block; background:#eef2ff; color:var(--primary); font-weight:700; font-size:0.82rem; padding:2px 10px; border-radius:999px; margin-right:8px; }
.q-stem { font-weight:600; font-size:0.97rem; color:#0f172a; }
.q-imgs { display:flex; flex-wrap:wrap; gap:10px; margin:10px 0; }
.q-img { max-width:100%; height:auto; max-height:360px; border:1px solid var(--border); border-radius:10px; background:#fff; padding:4px; }
.q-opts { margin:10px 0; display:flex; flex-direction:column; gap:6px; }
.opt-choice { text-align:left; width:100%; padding:9px 14px; background:#f8fafc; border:1px solid rgba(15,23,42,0.1); border-radius:9px; font-size:0.93rem; color:var(--text); font-family:inherit; cursor:pointer; line-height:1.55; transition:all 0.15s; }
.opt-choice:hover { border-color:var(--primary); background:#eef2ff; }
.opt-choice.picked-right { background:#dcfce7 !important; border-color:#16a34a !important; color:#15803d !important; font-weight:700; }
.opt-choice.picked-wrong { background:#fee2e2 !important; border-color:#dc2626 !important; color:#b91c1c !important; font-weight:700; }
.q-opt-line { margin:4px 0; padding:6px 10px; background:#f8fafc; border-radius:8px; font-size:0.93rem; }
.ans-box { margin-top:12px; padding:14px 16px; background:#fafafa; border:1px solid var(--border); border-radius:10px; font-size:0.92rem; }
.ans-row { display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-bottom:6px; }
.badge-wrong { background:var(--wrong-bg); color:var(--wrong-tx); padding:3px 10px; border-radius:6px; font-weight:700; font-size:0.84rem; }
.badge-right { background:var(--right-bg); color:var(--right-tx); padding:3px 10px; border-radius:6px; font-weight:700; font-size:0.84rem; }
.ans-exp { color:#475569; margin-top:6px; }
.card-actions { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
.toggle-one, .master-btn { padding:5px 12px; font-size:0.82rem; border-radius:7px; border:1px solid rgba(15,23,42,0.14); background:#fff; cursor:pointer; color:#475569; font-weight:600; font-family:inherit; transition:all 0.15s; }
.toggle-one:hover { background:#eef2ff; border-color:var(--primary); color:var(--primary); }
.master-btn.done { background:#dcfce7; border-color:#22c55e; color:#15803d; }
.is-hidden .ans-box { display:none; }
@media print {
  .toolbar, .card-actions { display:none !important; }
  .is-hidden .ans-box { display:block !important; }
  body { background:#fff; padding:0; }
  .q-card { box-shadow:none; break-inside:avoid; }
}
"""

WRONG_JS = """
const V2_KEY = 'study_mastery_v2';
const REL_FILE = document.body.dataset.relfile || location.pathname;
let onlyUnmastered = false;

function readAllV2() {
  try { return JSON.parse(localStorage.getItem(V2_KEY) || '{}'); } catch { return {}; }
}
function savePageState(itemsMap) {
  const all = readAllV2();
  const total = document.querySelectorAll('.q-card').length;
  const done = Object.keys(itemsMap).length;
  all[REL_FILE] = { done, total, items: itemsMap, updatedAt: Date.now() };
  try { localStorage.setItem(V2_KEY, JSON.stringify(all)); } catch {}
}
function getPageItems() {
  const all = readAllV2();
  return (all[REL_FILE] && all[REL_FILE].items) ? all[REL_FILE].items : {};
}
function updateProgress() {
  const cards = document.querySelectorAll('.q-card');
  const done = document.querySelectorAll('.q-card.mastered').length;
  const pct = cards.length ? Math.round((done / cards.length) * 100) : 0;
  const fill = document.getElementById('progFill');
  const txt = document.getElementById('progText');
  const banner = document.getElementById('celebrateBanner');
  const fBtn = document.getElementById('filterUnmasteredBtn');
  if (fill) fill.style.width = pct + '%';
  if (txt) txt.textContent = `已掌握 ${done} / ${cards.length} 題 (${pct}%)`;
  if (banner) banner.style.display = (cards.length > 0 && done === cards.length) ? 'block' : 'none';
  if (fBtn) fBtn.textContent = onlyUnmastered ? `🔍 顯示全部 (${cards.length})` : `🔍 只看未掌握 (${cards.length - done})`;
  applyFilter();
}
function applyFilter() {
  document.querySelectorAll('.q-card').forEach(card => {
    card.classList.toggle('filtered-out', onlyUnmastered && card.classList.contains('mastered'));
  });
}
function toggleUnmasteredFilter(btn) {
  onlyUnmastered = !onlyUnmastered;
  btn.classList.toggle('active', onlyUnmastered);
  updateProgress();
}
function toggleAll(show) {
  document.querySelectorAll('.q-card').forEach(card => {
    card.classList.toggle('is-hidden', !show);
    const btn = card.querySelector('.toggle-one');
    if (btn) btn.textContent = show ? '🙈 隱藏解答' : '👁️ 顯示解答';
  });
}
function toggleOne(btn) {
  const card = btn.closest('.q-card');
  const hidden = card.classList.toggle('is-hidden');
  btn.textContent = hidden ? '👁️ 顯示解答' : '🙈 隱藏解答';
}
function setMastered(card, idx, isDone) {
  card.classList.toggle('mastered', isDone);
  const btn = card.querySelector('.master-btn');
  if (btn) {
    btn.classList.toggle('done', isDone);
    btn.textContent = isDone ? '✓ 已掌握' : '○ 標記已掌握';
  }
  const items = getPageItems();
  if (isDone) items[String(idx)] = true; else delete items[String(idx)];
  savePageState(items);
  updateProgress();
}
function toggleMaster(btn, idx) {
  const card = btn.closest('.q-card');
  setMastered(card, idx, !card.classList.contains('mastered'));
}
function pickOption(btn, idx) {
  const card = btn.closest('.q-card');
  const ans = (card.dataset.answer || '').trim().toUpperCase();
  const picked = (btn.dataset.opt || '').trim().toUpperCase();
  card.querySelectorAll('.opt-choice').forEach(b => b.classList.remove('picked-right', 'picked-wrong'));
  if (ans && picked === ans) {
    btn.classList.add('picked-right');
    card.classList.remove('is-hidden');
    const tBtn = card.querySelector('.toggle-one');
    if (tBtn) tBtn.textContent = '🙈 隱藏解答';
    setMastered(card, idx, true);
  } else {
    btn.classList.add('picked-wrong');
    if (ans) {
      const rightBtn = card.querySelector(`.opt-choice[data-opt="${ans}"]`);
      if (rightBtn) rightBtn.classList.add('picked-right');
    }
    card.classList.remove('is-hidden');
    const tBtn = card.querySelector('.toggle-one');
    if (tBtn) tBtn.textContent = '🙈 隱藏解答';
  }
}
function resetQuiz() {
  if (!confirm('確定要清除本頁的作答與已掌握紀錄，重新測驗一次嗎？')) return;
  onlyUnmastered = false;
  const fBtn = document.getElementById('filterUnmasteredBtn');
  if (fBtn) fBtn.classList.remove('active');
  document.querySelectorAll('.q-card').forEach(card => {
    card.classList.remove('mastered', 'filtered-out');
    card.classList.add('is-hidden');
    card.querySelectorAll('.opt-choice').forEach(b => b.classList.remove('picked-right', 'picked-wrong'));
    const tBtn = card.querySelector('.toggle-one');
    if (tBtn) tBtn.textContent = '👁️ 顯示解答';
    const mBtn = card.querySelector('.master-btn');
    if (mBtn) { mBtn.classList.remove('done'); mBtn.textContent = '○ 標記已掌握'; }
  });
  savePageState({});
  updateProgress();
}
window.addEventListener('DOMContentLoaded', () => {
  if (localStorage.getItem('study_warm_mode') === '1') document.body.classList.add('warm-mode');
  window.addEventListener('message', e => {
    if (e.data && e.data.type === 'warm-mode') document.body.classList.toggle('warm-mode', !!e.data.enabled);
  });
  const items = getPageItems();
  document.querySelectorAll('.q-card').forEach((card, idx) => {
    if (items[String(idx)]) {
      card.classList.add('mastered');
      const btn = card.querySelector('.master-btn');
      if (btn) { btn.classList.add('done'); btn.textContent = '✓ 已掌握'; }
    }
  });
  savePageState(items);
  updateProgress();
});
"""

HANDOUT_AR_CSS = """
    /* ACTIVE_RECALL_STYLE_START */
    .cloze-btn { margin-left:auto; padding:4px 12px; border-radius:999px; border:1px solid #3b5bdb; background:#fff; color:#3b5bdb; font-size:0.82rem; font-weight:700; cursor:pointer; font-family:inherit; transition:all 0.15s; }
    .cloze-btn:hover, .cloze-btn.active { background:#3b5bdb; color:#fff; }
    body.cloze-mode .cloze-target { background:#cbd5e1 !important; color:transparent !important; border-radius:4px; padding:0 5px; cursor:pointer; user-select:none; transition:all 0.15s; }
    body.cloze-mode .cloze-target.revealed { background:#fef08a !important; color:#0f172a !important; }
    .check-box li { cursor:pointer; list-style:none; margin-left:-14px; padding:4px 8px; border-radius:6px; transition:background 0.15s; }
    .check-box li:hover { background:rgba(5,150,105,0.08); }
    .check-box li.checked { color:#047857; text-decoration:line-through; opacity:0.8; }
    @media print { .cloze-btn { display:none !important; } body.cloze-mode .cloze-target { background:transparent !important; color:inherit !important; } }
    /* ACTIVE_RECALL_STYLE_END */
"""

HANDOUT_AR_JS = r"""
<!-- ACTIVE_RECALL_SCRIPT_START -->
<script>
(function() {
  const CHECK_KEY = 'handout_checks_' + location.pathname;
  function isWorthBlanking(el) {
    if (el.classList.contains('cloze') || el.classList.contains('highlight')) return true;
    // Skip headings, warning prefixes, and first-column table labels
    if (el.closest('h1,h2,h3,h4,.check-box')) return false;
    const td = el.closest('td');
    if (td && td.cellIndex === 0) return false;
    const txt = (el.textContent || '').trim();
    if (!txt || txt.length > 26) return false;
    if (/^(⚠️|💡|步驟|案件|口訣|記法|記憶點|提醒|註)/.test(txt)) return false;
    // Skip leading label/question in an <li> or <p> (e.g., "<li><strong>澎湖少雨原因</strong>：...")
    const parent = el.parentElement;
    if (parent && (parent.tagName === 'LI' || parent.tagName === 'P')) {
      const firstEl = parent.firstElementChild;
      const nextText = (el.nextSibling && el.nextSibling.nodeType === 3) ? el.nextSibling.textContent.trim() : '';
      if (firstEl === el && (/^[：:？?]/.test(nextText) || /[：:？?]$/.test(txt))) return false;
    }
    return true;
  }
  function toggleCloze(btn) {
    const on = document.body.classList.toggle('cloze-mode');
    btn.classList.toggle('active', on);
    btn.textContent = on ? '👁️ 結束挖空自測' : '🎯 考點挖空自測';
    if (!on) document.querySelectorAll('.cloze-target.revealed').forEach(el => el.classList.remove('revealed'));
  }
  window.toggleCloze = toggleCloze;
  document.addEventListener('DOMContentLoaded', () => {
    const toc = document.querySelector('.toc-bar');
    if (toc && !toc.querySelector('.cloze-btn')) {
      const btn = document.createElement('button');
      btn.className = 'cloze-btn';
      btn.textContent = '🎯 考點挖空自測';
      btn.onclick = () => toggleCloze(btn);
      toc.appendChild(btn);
    }
    const explicit = document.querySelectorAll('.card .cloze');
    const candidates = explicit.length > 0 ? explicit : document.querySelectorAll('.card strong, .card .highlight');
    candidates.forEach(el => {
      if (isWorthBlanking(el)) {
        el.classList.add('cloze-target');
        el.addEventListener('click', () => {
          if (document.body.classList.contains('cloze-mode')) el.classList.toggle('revealed');
        });
      }
    });
    let saved = {};
    try { saved = JSON.parse(localStorage.getItem(CHECK_KEY) || '{}'); } catch {}
    document.querySelectorAll('.check-box li').forEach((li, i) => {
      const raw = li.textContent.trim();
      const bodyTxt = raw.replace(/^[□☑✓]\s*/, '');
      function renderLi(done) {
        li.classList.toggle('checked', done);
        li.textContent = (done ? '☑ ' : '□ ') + bodyTxt;
      }
      renderLi(!!saved[i]);
      li.addEventListener('click', () => {
        saved[i] = !saved[i];
        renderLi(saved[i]);
        try { localStorage.setItem(CHECK_KEY, JSON.stringify(saved)); } catch {}
      });
    });
  });
})();
</script>
<!-- ACTIVE_RECALL_SCRIPT_END -->
"""

FULLWIDTH_MAP = {"Ａ": "A", "Ｂ": "B", "Ｃ": "C", "Ｄ": "D"}


def fmt(t: str) -> str:
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def extract_letter(text: str) -> str:
    m = re.match(r"^\s*\(([ＡＢＣＤA-D])\)", text or "")
    if not m:
        return ""
    ch = m.group(1)
    return FULLWIDTH_MAP.get(ch, ch.upper())


def render_wrong_html(md_path: pathlib.Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    title = md_path.stem
    for l in lines:
        if l.startswith("# "):
            title = l[2:].strip()
            break

    rel_file = md_path.with_suffix(".html").relative_to(BASE).as_posix()

    out = []
    passage_buf = []
    q_cur = None
    q_idx = 0

    def flush_passage():
        nonlocal passage_buf
        if passage_buf:
            out.append('<div class="passage-box">' + "<br>".join(fmt(p) for p in passage_buf) + "</div>")
            passage_buf = []

    def flush_question():
        nonlocal q_cur, q_idx
        if not q_cur:
            return
        num = q_cur["num"]
        stem = q_cur["stem"]
        opts = q_cur["opts"]
        student = q_cur["student"]
        correct = q_cur["correct"]
        exp = q_cur["exp"]
        ans_letter = extract_letter(correct)

        opts_html = ""
        if q_cur.get("imgs"):
            img_tags = []
            for img_u in q_cur["imgs"]:
                if img_u.startswith("http"):
                    img_tags.append(
                        f'<a href="{html.escape(img_u)}" target="_blank" rel="noopener">'
                        f'<img class="q-img" src="{html.escape(img_u)}" alt="附圖" loading="lazy"></a>'
                    )
                else:
                    img_tags.append(f'<span class="q-opt-line">{fmt(img_u)}</span>')
            opts_html += '<div class="q-imgs">' + "".join(img_tags) + "</div>"

        if opts:
            opt_items = []
            for o in opts:
                parts = re.split(r"(?=\([ＡＢＣＤA-D]\))", o)
                for p in parts:
                    p = p.strip().rstrip("/").strip()
                    if p:
                        opt_items.append(p)
            btn_list = []
            for x in opt_items:
                ol = extract_letter(x)
                if ol and ans_letter:
                    btn_list.append(
                        f'<button class="opt-choice" data-opt="{ol}" onclick="pickOption(this, {q_idx})">{fmt(x)}</button>'
                    )
                else:
                    btn_list.append(f'<div class="q-opt-line">{fmt(x)}</div>')
            opts_html += '<div class="q-opts">' + "".join(btn_list) + "</div>"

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
            f'<div class="q-card is-hidden" data-answer="{ans_letter}">'
            f'<div class="q-header"><div class="q-stem"><span class="q-num">{fmt(num)}</span>{fmt(stem)}</div></div>'
            f"{opts_html}{ans_html}"
            f'<div class="card-actions">'
            f'<button class="toggle-one" onclick="toggleOne(this)">👁️ 顯示解答</button>'
            f'<button class="master-btn" onclick="toggleMaster(this, {q_idx})">○ 標記已掌握</button>'
            f"</div></div>"
        )
        q_idx += 1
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
        f'<body data-relfile="{html.escape(rel_file)}"><div class="toolbar"><div class="toolbar-top">'
        f'<div class="toolbar-title">{html.escape(title)}</div>'
        f'<div class="toolbar-btns">'
        f'<button class="btn" id="filterUnmasteredBtn" onclick="toggleUnmasteredFilter(this)">🔍 只看未掌握</button>'
        f'<button class="btn" onclick="toggleAll(true)">👁️ 全部顯示</button>'
        f'<button class="btn" onclick="toggleAll(false)">🙈 全部遮蔽</button>'
        f'<button class="btn" onclick="resetQuiz()">🔄 重新測驗</button>'
        f'<button class="btn" onclick="window.print()">🖨️ 列印</button>'
        f'</div></div>'
        f'<div class="progress-wrap"><span id="progText">已掌握 0 題</span><div class="progress-track"><div class="progress-fill" id="progFill"></div></div></div>'
        f'<div class="celebrate-banner" id="celebrateBanner">🎉 太棒了！本份錯題已全部掌握！</div>'
        f'</div><div class="container">'
        + "\n".join(out)
        + f"</div><script>{WRONG_JS}</script></body></html>"
    )
    out_path = md_path.with_suffix(".html")
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path.name


def enhance_handouts():
    enhanced = []
    for d in HANDOUT_DIRS:
        sub_dir = BASE / d
        if not sub_dir.exists():
            continue
        for hp in sorted(sub_dir.glob("*.html")):
            if "_wrong" in hp.name:
                continue
            t = hp.read_text(encoding="utf-8")
            # Strip previous injection idempotently
            t = re.sub(r"\s*/\* ACTIVE_RECALL_STYLE_START \*/[\s\S]*?/\* ACTIVE_RECALL_STYLE_END \*/\s*", "\n", t)
            t = re.sub(r"\s*<!-- ACTIVE_RECALL_SCRIPT_START -->[\s\S]*?<!-- ACTIVE_RECALL_SCRIPT_END -->\s*", "\n", t)
            if "</style>" in t:
                t = t.replace("</style>", HANDOUT_AR_CSS + "\n  </style>", 1)
            if "</body>" in t:
                t = t.replace("</body>", HANDOUT_AR_JS + "\n</body>", 1)
            hp.write_text(t, encoding="utf-8")
            enhanced.append(hp.name)
    return enhanced


def build():
    rendered = []
    for d in SUBJECT_DIRS:
        sub_dir = BASE / d
        if sub_dir.exists():
            for md_file in sorted(sub_dir.glob("*_wrong*.md")):
                rendered.append(render_wrong_html(md_file))

    enhanced = enhance_handouts()

    manifest_json = MANIFEST_PATH.read_text(encoding="utf-8").strip()
    manifest = json.loads(manifest_json)
    weeks = manifest.get("weeks", [])

    if INDEX_PATH.exists():
        index_html = INDEX_PATH.read_text(encoding="utf-8")
        pattern = r"const FALLBACK_MANIFEST = \{[\s\S]*?\};\s*(?=\r?\n\s*let manifestData)"
        replacement = f"const FALLBACK_MANIFEST = {manifest_json};\n"
        new_html, count = re.subn(pattern, replacement, index_html, count=1)
        if count == 1:
            INDEX_PATH.write_text(new_html, encoding="utf-8")
            print(f"Rendered {len(rendered)} wrong HTML(s), enhanced {len(enhanced)} handout(s), synced index.html ({len(weeks)} weeks).")
        else:
            print(f"Rendered {len(rendered)} wrong HTML(s), enhanced {len(enhanced)} handout(s), WARNING: index.html fallback not matched.")


if __name__ == "__main__":
    build()
