// CVAT Windows | Local quick reference. Same-origin folder shortcuts, no annotation access.
((mount) => {
    'use strict';
    // Observe committed navigations only. Do not wrap CVAT's History API or its router.
    let widget, previous;
    function route() {
        if (previous === location.href) return;
        previous = location.href;
        const annotation = /^\/tasks\/\d+\/jobs\/\d+\/?$/i.test(location.pathname);
        if (annotation) {
            widget?.unmount();
            widget = undefined;
        } else if (!widget) {
            widget = mount();
        } else {
            widget.closePanel();
        }
    }
    if (window.navigation) {
        window.navigation.addEventListener('currententrychange', route);
    } else {
        window.addEventListener('popstate', route);
        // Older engines don't signal pushState/replaceState. No page event interception.
        setInterval(route, 150);
    }
    window.addEventListener('pageshow', route);
    route();
})(function mountNotes() {
    'use strict';
    if (document.getElementById('local-cvat-notes')) return;
    const events = new AbortController();
    const {signal} = events;
    const host = document.createElement('div');
    host.id = 'local-cvat-notes';
    host.lang = 'zh-CN';
    const ui = host.attachShadow({mode:'open'});
    const book = '<svg aria-hidden="true" viewBox="0 0 32 32" width="28" height="28" fill="none"><rect x="6" y="4" width="21" height="25" rx="3.5" fill="#185ccc"/><rect x="6" y="3" width="21" height="24" rx="3.5" fill="#2479f3"/><path d="M10 3v24H9a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z" fill="#1255bf"/><path d="M4.5 8h4m-4 7h4m-4 7h4" stroke="#8fbfff" stroke-width="2.4" stroke-linecap="round"/><path d="M14 10h8m-8 5h8m-8 5h5" stroke="white" stroke-width="1.9" stroke-linecap="round"/></svg>';
    const pages = [
        ['新建图片任务', String.raw`
            <li>把原图放到 <button type="button" class="folder" data-folder="images" disabled>加载中…</button>，原始 Mask 单独存放。</li>
            <li>填写任务名并设置标签。在 <b>Select files</b> 里选 <b>Connected file share</b>，勾选原图。</li>
            <li>看到 <b>No data</b> 时，先检查上面的目录是否有图片，放入后重新打开文件列表。</li>
            <li>展开 <b>Advanced configuration</b>，确认 <b>Copy data into CVAT</b> 关闭、<b>Use cache</b> 开启。</li>
            <li>创建后请保持原图目录可用，不要移动、改名或替换关联的原图。</li>`],
        ['导入与修改 Mask', `
            <li>先创建图片任务。已有 PNG 需先匹配原图并转换成独立 Mask 对象，放入文件夹不会自动导入。</li>
            <li>选 <b>Upload annotations</b> → <b>CVAT 1.1</b>，上传匹配的 XML 或 ZIP，关闭 <b>Convert masks to polygons</b>。</li>
            <li>核对 <b>Import mode</b>。默认的 <b>Replace</b> 会替换已有标注，<b>Append</b> 会保留并追加。重复追加可能生成重复对象。</li>
            <li>不同对象可以重叠，清除下层像素的按钮已禁用。橡皮擦只修改当前对象。</li>
            <li>批量处理前，先用少量副本检查灰阶、方向和像素对齐。</li>`],
        ['保存与独立导出', `
            <li>先结束画笔操作，再按 <kbd>Ctrl</kbd> + <kbd>S</kbd>，确认保存成功。默认不自动保存。</li>
            <li>在 <b>Menu</b> 选 <b>Export job dataset</b>。导出整个任务时选 <b>Export task dataset</b>。</li>
            <li>选择 <b>Independent Mask PNG 1.0</b>。每个 Mask 单独生成一张原图尺寸的二值图，同类也不合并。仅需 Mask 时关闭 <b>Save images</b>。</li>
            <li>到 <b>Requests</b> 下载 ZIP。查看 <b>masks</b> 目录和 <b>manifest.jsonl</b> 对照清单。</li>
            <li>保留其他标注和属性可另存 <b>CVAT for images 1.1</b>。<b>Segmentation mask 1.1</b> 会丢失重叠信息。</li>`],
        ['文件存放位置', String.raw`
            <li>软件与启动脚本<button type="button" class="folder path" data-folder="app" disabled>加载中…</button></li>
            <li>数据库、缓存和日志<button type="button" class="folder path" data-folder="state" disabled>加载中…</button>请勿直接改动 pgdata。</li>
            <li>挂载的原图<button type="button" class="folder path" data-folder="images" disabled>加载中…</button></li>
            <li>原始 Mask，按类别分目录<button type="button" class="folder path" data-folder="masks" disabled>加载中…</button></li>
            <li>建议另存导出结果<button type="button" class="folder path" data-folder="exports" disabled>加载中…</button></li>`],
        ['启动、关闭与备份', String.raw`
            <li>在 <button type="button" class="folder" data-folder="app" disabled>加载中…</button> 双击 <b>启动CVAT.cmd</b>。已启动时直接访问 <b>localhost:3000</b>。</li>
            <li>初始用户名见上游发行包说明。双击 <b>查看初始密码.cmd</b> 查看初始密码，改密后文件不会同步更新。</li>
            <li>确认保存且传输完成，双击 <b>关闭CVAT.cmd</b>，输入 <kbd>Y</kbd>。只关浏览器不会停止服务。</li>
            <li>用 <b>检查CVAT状态.cmd</b> 查看状态。异常时查看 <code>state\start-error.log</code> 和 <code>state\logs\services</code>。</li>
            <li>完全关闭后备份整个 <b>state</b> 和原始资料。备份包含密钥，请勿外发。未开启自动备份。</li>`],
    ];
    ui.innerHTML = `
    <style>
    :host {all:initial; position:fixed; left:calc(89.5vw - 20px); top:calc(86.7vh - 20px);
      display:block; width:40px;height:40px;z-index:990;color:#202837;
      font:14px/1.6 "Microsoft YaHei UI","Microsoft YaHei","PingFang SC",sans-serif;}
    :host([hidden]),[hidden]{display:none!important}
    *,*::before,*::after{box-sizing:border-box}
    button,summary{font:inherit;cursor:pointer;border:0;background:none;color:inherit;padding:0;user-select:none}
    button:focus-visible,summary:focus-visible{outline:2px solid #1677ff;outline-offset:-2px}
    button{display:grid;place-items:center}
    #open{width:40px;height:40px;touch-action:none;background:white;border:1px solid #dce3ec;
      border-radius:12px;box-shadow:0 2px 5px #162d4910,0 5px 16px #162d4914;
      transition:opacity .35s,box-shadow .18s,border-color .18s}
    #open svg{pointer-events:none}
    #hint{position:absolute;top:47px;left:var(--hint-x,-18px);z-index:1;
      width:76px;line-height:23px;text-align:center;font-size:12px;font-weight:400;
      color:white;background:#293548;border-radius:5px;box-shadow:0 2px 6px #13213d20;
      white-space:nowrap;pointer-events:none;user-select:none;visibility:hidden}
    #hint::before{content:"";position:absolute;top:-3px;left:calc(17px - var(--hint-x,-18px));
      height:6px;width:6px;background:inherit;transform:rotate(45deg)}
    :host([hovering]:not([moving])) #open:hover:not(:active) + #hint{visibility:visible}
    #open:hover,#open[aria-expanded=true]{border-color:#a9cbff;box-shadow:0 4px 15px #1257a921}
    :host([idle]) #open{opacity:.24}
    :host([idle]) #open:hover,:host([idle]) #open:active,
    :host([idle]:hover) #open{opacity:1;transition:opacity .1s}
    :host([moving]) #open{cursor:grabbing;transform:scale(1.06);border-color:#1677ff}
    section{position:absolute;bottom:52px;right:0;width:min(360px,calc(100vw - 24px));
      background:#fff;border:1px solid #e1e5ec;border-radius:15px;
      box-shadow:0 10px 38px #182f4f18,0 2px 9px #182f4f0a;
      display:flex;flex-direction:column;overflow:hidden;max-height:calc(100vh - 84px)}
    header{display:flex;gap:9px;align-items:center;padding:14px 14px 14px 16px;
      border-bottom:1px solid #e9edf3;font-size:16px;font-weight:600}
    header>svg{width:23px;height:23px}
    #close{margin-left:auto;width:27px;height:27px;color:#626e80;border-radius:6px}
    #close:hover{background:#f1f4f8;color:#182231}
    main{overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;padding:0 17px}
    details+details{border-top:1px solid #edf0f4}
    summary{display:flex;align-items:center;gap:11px;list-style:none;min-height:44px;font-weight:600}
    summary::-webkit-details-marker{display:none}
    summary span{color:#778599;font:600 12px/1 Arial,sans-serif;letter-spacing:.03em}
    summary::after{content:"";width:7px;height:7px;border-bottom:1.5px solid #8190a4;
      border-right:1.5px solid #8190a4;transform:rotate(45deg);margin:0 5px 4px auto}
    details[open] summary,details[open] summary span,summary:hover{color:#1164d9}
    details[open] summary::after{transform:rotate(225deg);margin-bottom:-4px;border-color:currentColor}
    ul{padding:0 0 14px 25px;margin:0;color:#485569;font-size:13px;line-height:1.72;overflow-wrap:anywhere}
    li{padding-left:2px}li+li{margin-top:8px}li::marker{color:#75aaf5}
    b{color:#263752;font-weight:600}
    code,kbd{padding:1px 4px;border-radius:4px;background:#f0f5fc;color:#1b56a7;
      font:12.5px/1.65 Consolas,monospace;box-decoration-break:clone;-webkit-box-decoration-break:clone}
    .folder{display:inline;max-width:100%;padding:1px 4px;border-radius:4px;
      font:700 12.5px/1.65 Consolas,monospace;color:#1258c9;background:#eff5ff;
      text-decoration:underline;text-underline-offset:2px;text-align:left;
      white-space:normal;overflow-wrap:anywhere;vertical-align:baseline}
    .folder:hover:not(:disabled){background:#dceaff;color:#0646aa}
    .folder:disabled{color:#78859a;background:#f4f6f9;text-decoration:none;cursor:default}
    .folder.path{display:block;width:fit-content;margin:3px 0}
    #feedback{padding:7px 16px;color:#ad360d;background:#fff6ed;font-size:13px}kbd{border:1px solid #d7dfea;border-bottom-width:2px}
    @media(prefers-reduced-motion:reduce){#open{transition:none!important}}
    </style>
    <button id="open" aria-label="本机使用要点" aria-describedby="hint" aria-controls="guide"
      aria-haspopup="dialog" aria-expanded="false">${book}</button>
    <span id="hint" role="tooltip">拖动可移动</span>
    <section id="guide" role="dialog" aria-labelledby="heading" hidden>
      <header>${book}<span id="heading">本机使用要点</span>
        <button id="close" aria-label="关闭使用要点"><svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M5 5l10 10M5 15L15 5"/></svg></button>
      </header>
      <main>${pages.map(([title, body], i) => `<details name="topics"><summary><span>0${i+1}</span>${title}</summary><ul>${body}</ul></details>`).join('')}</main>
      <div id="feedback" role="status" hidden></div>
    </section>`;
    const button = ui.querySelector('#open');
    const panel = ui.querySelector('#guide');
    const topics = ui.querySelectorAll('details');
    const scroller = ui.querySelector('main');
    const holdMs = 360, dragThreshold = 4, idleMs = 120000, margin = 10, size = 40, gap = 10;
    const key = 'cvat.local-notes.position.v1';
    let position = [0.895, 0.867], press = null, ignoreClick = false;
    let timer, deadline, lastPage = '';
    try {
        const saved = JSON.parse(localStorage.getItem(key));
        if (Array.isArray(saved) && saved.length === 2 &&
            saved.every(n => Number.isFinite(n) && n >= 0 && n <= 1)) position = saved;
    } catch { /* Private browsing or unavailable storage. */ }

    function checkIdle() {
        clearTimeout(timer);
        const left = deadline - Date.now();
        host.toggleAttribute('idle', left <= 0 && !press);
        if (left > 0) timer = setTimeout(checkIdle, left);
    }
    function interact() {
        deadline = Date.now() + idleMs;
        checkIdle();
    }
    // Use the center of the button as the anchor, including after viewport changes.
    const clamp = (value, max) => Math.max(margin, Math.min(value, max - margin));
    function place() {
        const w = document.documentElement.clientWidth;
        const h = document.documentElement.clientHeight;
        const [cx, cy] = [position[0] * w, position[1] * h];
        const x = clamp(Math.round(cx - size / 2), w - size);
        const y = clamp(Math.round(cy - size / 2), h - size - 30);
        host.style.setProperty('--hint-x', (clamp(x + size / 2 - 38, w - 76) - x) + 'px');
        host.style.left = x + 'px';
        host.style.top = y + 'px';
        if (panel.hidden) return;
        const width = Math.min(360, w - 2 * margin);
        const above = y - gap - margin, below = h - y - size - gap - margin;
        const onLeft = x - gap - width >= margin;
        const onRight = x + size + gap + width <= w - margin;
        const side = Math.max(above, below) < 470 && (onLeft || onRight);
        const height = side ? h - margin * 2 : Math.max(above, below);
        const left = side ? (onLeft ? x - gap - width : x + size + gap)
            : clamp(x + size - width, w - width);
        panel.style.width = width + 'px';
        panel.style.maxHeight = Math.max(0, height) + 'px';
        panel.style.left = (left - x) + 'px';
        panel.style.right = 'auto';
        panel.style.top = side ? (clamp(y - panel.offsetHeight / 2 + size / 2, h - panel.offsetHeight) - y) + 'px'
            : (above >= below ? 'auto' : size + gap + 'px');
        panel.style.bottom = side || below > above ? 'auto' : size + gap + 'px';
    }
    const shortcuts = [...ui.querySelectorAll('[data-folder]')];
    const feedback = ui.querySelector('#feedback');
    const folderURL = '/local-ui/folders/';
    const options = {mode:'same-origin', credentials:'same-origin', redirect:'error', cache:'no-store', signal};
    const headers = {'X-CVAT-Folders':'1'};
    let csrf = '', pending = false, sequence = 0;
    function warn(text) {
        feedback.hidden = !text;
        feedback.textContent = text;
        if (!panel.hidden) place();
    }
    async function loadFolders() {
        const id = ++sequence;
        warn('');
        for (const link of shortcuts) link.disabled = true;
        try {
            const response = await fetch(folderURL, {...options, headers});
            if (!response.ok) throw new Error();
            const data = await response.json();
            if (signal.aborted || id !== sequence) return;
            csrf = data.csrf;
            for (const link of shortcuts) {
                const path = data.folders[link.dataset.folder];
                link.textContent = path || '未设置';
                link.disabled = !path;
                link.title = path ? '在文件资源管理器中打开' : '请在本机配置此目录';
            }
            place();
        } catch {
            if (signal.aborted || id !== sequence) return;
            for (const link of shortcuts) link.textContent = '暂不可用';
            warn('无法读取目录，请检查登录状态后重新展开说明。');
        }
    }
    for (const link of shortcuts) {
        link.addEventListener('click', async () => {
            if (pending || link.disabled || !csrf) return;
            pending = true;
            warn('');
            try {
                const response = await fetch(folderURL + link.dataset.folder + '/', {
                    ...options, method:'POST', headers:{...headers,'X-CSRFToken':csrf},
                });
                if (signal.aborted) return;
                if (response.status === 403) warn('请检查登录状态后重新展开说明。');
                else if (!response.ok) warn('无法打开文件夹，请检查目录和磁盘是否可用。');
            } catch {
                if (!signal.aborted) warn('本机服务不可用，请稍后再试。');
            } finally {
                pending = false;
            }
        }, {signal});
    }
    function show(visible) {
        panel.hidden = !visible;
        button.setAttribute('aria-expanded', String(visible));
        if (visible) {
            button.focus({preventScroll:true});
            loadFolders();
            if (location.pathname !== lastPage) {
                lastPage = location.pathname;
                topics[0].open = true;
            }
            place();
            scroller.scrollTop = 0;
            const current = ui.querySelector('details[open]');
            if (current && current.offsetTop > scroller.clientHeight / 2) {
                scroller.scrollTop = current.offsetTop - scroller.offsetTop;
            }
        }
    }
    function clearHint() { host.removeAttribute('hovering'); }
    button.addEventListener('pointerenter', e => {
        if (e.pointerType === 'mouse' && !e.buttons && !press) host.setAttribute('hovering', '');
    }, {signal});
    button.addEventListener('pointerleave', clearHint, {signal});
    window.addEventListener('blur', clearHint, {signal});
    function beginDrag() {
        if (!press || press.ready) return;
        clearTimeout(press.job);
        press.ready = true;
        ignoreClick = true;
        clearHint();
        host.setAttribute('moving', '');
        interact();
    }
    button.addEventListener('pointerdown', e => {
        clearHint();
        if (!e.isPrimary || e.button !== 0 || press) return;
        ignoreClick = false;
        const rect = button.getBoundingClientRect();
        press = {id:e.pointerId, x:e.clientX, y:e.clientY,
            dx:rect.left + size / 2 - e.clientX, dy:rect.top + size / 2 - e.clientY};
        button.setPointerCapture(e.pointerId);
        press.job = setTimeout(beginDrag, holdMs);
    }, {signal});
    function moveDrag(e) {
        if (!press || press.id !== e.pointerId) return;
        if (!press.ready) {
            // A quick drag and a stationary long press both enter drag mode.
            if (Math.hypot(e.clientX - press.x, e.clientY - press.y) < dragThreshold) return;
            beginDrag();
        }
        const w = document.documentElement.clientWidth, h = document.documentElement.clientHeight;
        const coord = (n, max) => (clamp(n - size / 2, max - size) + size / 2) / max;
        position = [coord(e.clientX + press.dx, w), coord(e.clientY + press.dy, h)];
        press.moved = true;
        place();
    }
    button.addEventListener('pointermove', moveDrag, {signal});
    function release(e) {
        if (!press || (e.pointerId !== undefined && press.id !== e.pointerId)) return;
        if (e.type === 'pointerup' && (e.clientX !== press.x || e.clientY !== press.y || press.moved)) {
            moveDrag(e);
        }
        clearTimeout(press.job);
        if (press.moved) {
            try { localStorage.setItem(key, JSON.stringify(position)); } catch {}
        }
        press = null;
        host.removeAttribute('moving');
        if (ui.activeElement === button) button.blur();
        interact();
    }
    for (const name of ['pointerup','pointercancel','lostpointercapture']) button.addEventListener(name, release, {signal});
    window.addEventListener('blur', release, {signal});
    button.addEventListener('contextmenu', e => e.preventDefault(), {signal});
    button.addEventListener('click', e => {
        if (!ignoreClick || !e.detail) show(panel.hidden);
        ignoreClick = false;
    }, {signal});
    function dismiss(e) {
        show(false);
        if (!e || !e.detail) button.focus({preventScroll:true});
        else ui.activeElement?.blur();
    }
    ui.querySelector('#close').addEventListener('click', dismiss, {signal});
    for (const topic of topics) {
        topic.addEventListener('toggle', () => {
            if (panel.hidden || !topic.open) return;
            place();
            const y = topic.offsetTop - scroller.offsetTop;
            if (y < scroller.scrollTop || y + topic.offsetHeight > scroller.scrollTop + scroller.clientHeight) {
                scroller.scrollTop = y;
            }
        }, {signal});
    }
    for (const name of ['pointerdown','click','wheel','keydown']) {
        ui.addEventListener(name, interact, {capture:true, passive:true,signal});
    }
    scroller.addEventListener('scroll', interact, {passive:true,signal});
    // Only handle input inside the guide. Never cancel a drawing or capture a page shortcut.
    ui.addEventListener('keydown', e => {
        if (e.key === 'Escape' && !panel.hidden) {
            e.preventDefault();
            e.stopPropagation();
            dismiss();
        } else if (!e.ctrlKey && !e.altKey && !e.metaKey &&
            (['Enter',' '].includes(e.key) ||
             (!panel.hidden && ['ArrowUp','ArrowDown','PageUp','PageDown','Home','End'].includes(e.key)))) {
            e.stopPropagation();
        }
    }, {signal});
    document.addEventListener('pointerdown', e => {
        if (!e.composedPath().includes(host)) {
            if (!panel.hidden) show(false);
            ui.activeElement?.blur();
        }
    }, {capture:true,signal});
    window.addEventListener('resize', place, {signal});
    document.addEventListener('visibilitychange', () => {
        if (!document.hidden && !host.hidden) { checkIdle(); place(); }
    }, {signal});
    // Follow the signed-in header, without monitoring mutations on the drawing canvas.
    host.hidden = true;
    document.body.append(host);
    const root = document.getElementById('root') || document.body;
    const watcher = new MutationObserver(sync);
    function sync() {
        const header = root.querySelector('.cvat-header');
        watcher.disconnect();
        if (!header) {
            host.hidden = true;
            show(false);
            clearTimeout(timer);
            watcher.observe(root, {childList:true,subtree:true});
            return;
        }
        for (let n = header.parentElement; n; n = n.parentElement) {
            watcher.observe(n, {childList:true});
            if (n === root) break;
        }
        if (host.hidden) {
            host.hidden = false;
            interact();
        }
        if (!press) place();
    }
    sync();
    function unmount() {
        watcher.disconnect();
        events.abort();
        clearTimeout(timer);
        if (press) {
            clearTimeout(press.job);
            const id = press.id;
            press = null;
            if (button.hasPointerCapture(id)) button.releasePointerCapture(id);
        }
        show(false);
        host.remove();
    }
    function closePanel() {
        show(false);
        clearHint();
        if (!host.hidden) place();
    }
    return {unmount, closePanel};
});
