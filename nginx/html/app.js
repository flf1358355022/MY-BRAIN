/* MY-BRAIN — frontend logic */
const API = '/api';

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

async function api(path, opts = {}) {
  const r = await fetch(API + path, opts);
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  return r.json();
}

function escapeHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[c]);
}

function fmtDate(ts) {
  if (!ts) return '';
  const d = new Date(ts * 1000);
  const now = Date.now() / 1000;
  const diff = now - ts;
  if (diff < 60) return '刚刚';
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  if (diff < 86400 * 7) return `${Math.floor(diff / 86400)} 天前`;
  return d.toISOString().slice(0, 10);
}

function noteItem(n) {
  const badgeClass = `badge-${n.type || 'other'}`;
  const tags = (n.tags || []).slice(0, 3).map(t => `<span class="tag-pill" style="font-size:10px;padding:2px 6px;">${escapeHtml(t)}</span>`).join(' ');
  return `
    <li data-path="${escapeHtml(n.path)}">
      <div class="note-title">
        <span class="badge ${badgeClass}">${escapeHtml(n.type || 'other')}</span>
        ${escapeHtml(n.title)}
      </div>
      <div class="note-meta">
        ${n.project ? `<span>📁 ${escapeHtml(n.project)}</span>` : ''}
        <span>🕐 ${fmtDate(n.mtime)}</span>
        ${tags ? `<span>${tags}</span>` : ''}
      </div>
      ${n.summary ? `<div class="note-summary">${escapeHtml(n.summary)}</div>` : ''}
    </li>
  `;
}

async function loadStats() {
  try {
    const s = await api('/stats');
    document.querySelector('[data-key="total"]').textContent = s.total ?? 0;
    document.querySelector('[data-key="this_month"]').textContent = s.this_month ?? 0;
    document.querySelector('[data-key="today"]').textContent = s.today ?? 0;
    document.querySelector('[data-key="ai_chats"]').textContent = (s.by_type && s.by_type['ai-chat']) || 0;

    // 项目
    const pl = $('#project-list');
    const projects = Object.entries(s.by_project || {});
    pl.innerHTML = projects.length
      ? projects.map(([name, count]) => `
          <li><span class="project-name">📁 ${escapeHtml(name)}</span><span class="project-count">${count} 篇</span></li>
        `).join('')
      : '<li class="muted">暂无项目笔记，给笔记加 frontmatter 的 project 字段即可。</li>';

    // 标签云
    const tc = $('#tag-cloud');
    const tags = Object.entries(s.top_tags || {});
    tc.innerHTML = tags.length
      ? tags.map(([t, c]) => `<span class="tag-pill" data-tag="${escapeHtml(t)}">${escapeHtml(t)}<span class="tag-count">${c}</span></span>`).join('')
      : '<span class="muted">暂无标签</span>';
  } catch (e) {
    console.error('stats error', e);
  }
}

async function loadRecent() {
  try {
    const { items } = await api('/notes?limit=10');
    const ul = $('#recent-list');
    ul.innerHTML = items.length
      ? items.map(noteItem).join('')
      : '<li class="muted">还没有笔记。让 AI 帮你写第一篇吧 → POST /api/archive</li>';
    bindNoteClicks(ul);
  } catch (e) {
    $('#recent-list').innerHTML = `<li class="muted">加载失败: ${escapeHtml(e.message)}</li>`;
  }
}

function bindNoteClicks(ul) {
  ul.querySelectorAll('li[data-path]').forEach(li => {
    li.addEventListener('click', () => openNote(li.dataset.path));
  });
}

async function openNote(path) {
  try {
    const n = await api('/notes/' + encodeURI(path));
    $('#modal-title').textContent = (n.metadata && n.metadata.title) || path;
    const meta = n.metadata || {};
    const metaParts = [];
    if (meta.date) metaParts.push(`📅 ${meta.date}`);
    if (meta.project) metaParts.push(`📁 ${meta.project}`);
    if (meta.type) metaParts.push(`🏷️ ${meta.type}`);
    if (meta.tags && meta.tags.length) metaParts.push(`# ${meta.tags.join(', ')}`);
    metaParts.push(`📄 ${path}`);
    $('#modal-meta').textContent = metaParts.join('  ·  ');
    $('#modal-content').textContent = n.content;
    $('#note-modal').classList.remove('hidden');
  } catch (e) {
    alert('加载失败: ' + e.message);
  }
}

async function doSearch(q) {
  if (!q || !q.trim()) {
    $('#search-results').classList.add('hidden');
    return;
  }
  try {
    const r = await api('/search?q=' + encodeURIComponent(q.trim()));
    $('#search-count').textContent = `(${r.total || 0} 条)`;
    const list = $('#search-list');
    list.innerHTML = (r.hits || []).length
      ? r.hits.map(noteItem).join('')
      : '<li class="muted">没有匹配的笔记</li>';
    bindNoteClicks(list);
    $('#search-results').classList.remove('hidden');
    $('#search-results').scrollIntoView({ behavior: 'smooth' });
  } catch (e) {
    alert('搜索失败: ' + e.message);
  }
}

// ====== 事件绑定 ======
$('#search-input').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') doSearch(e.target.value);
  if (e.key === 'Escape') { e.target.value = ''; $('#search-results').classList.add('hidden'); }
});
$('#search-close').addEventListener('click', () => $('#search-results').classList.add('hidden'));
$('#refresh-recent').addEventListener('click', (e) => { e.preventDefault(); loadRecent(); loadStats(); });
$('#modal-close').addEventListener('click', () => $('#note-modal').classList.add('hidden'));
$('#note-modal .modal-backdrop').addEventListener('click', () => $('#note-modal').classList.add('hidden'));

// 标签点击 → 搜索
document.addEventListener('click', (e) => {
  const pill = e.target.closest('.tag-pill[data-tag]');
  if (pill) {
    $('#search-input').value = pill.dataset.tag;
    doSearch(pill.dataset.tag);
  }
});

// 启动
loadStats();
loadRecent();

// 60s 自动刷新统计
setInterval(loadStats, 60000);
