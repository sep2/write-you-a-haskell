// mdBook 0.5.3 does not localize the HTML controls from book.language.
// Limit the changes to the UI: never substitute words in chapter text or code.
(() => {
  const labels = new Map([
    ['Table of contents', '目录'], ['Toggle Table of Contents', '显示或隐藏目录'],
    ['Change theme', '切换主题'], ['Themes', '主题'],
    ['Search (`/`)', '搜索（/）'], ['Toggle Searchbar', '显示或隐藏搜索栏'],
    ['Search this book ...', '搜索全书……'], ['Print this book', '打印本书'],
    ['Git repository', '源码仓库'], ['Copy to clipboard', '复制到剪贴板'],
    ['Run this code', '运行这段代码'], ['Show hidden lines', '显示隐藏行'],
    ['Page navigation', '章节导航'], ['Previous chapter', '上一章'], ['Next chapter', '下一章'],
  ]);
  for (const attr of ['title', 'aria-label', 'placeholder']) {
    for (const node of document.querySelectorAll(`[${attr}]`)) {
      const label = labels.get(node.getAttribute(attr));
      if (label) node.setAttribute(attr, label);
    }
  }
  // The published PDF sits next to the HTML, not in a standalone mdBook build.
  const toolbar = document.querySelector('.menu-bar .right-buttons');
  if (toolbar && location.hostname === 'sep2.github.io') {
    const pdf = document.createElement('a');
    pdf.href = 'write-you-a-haskell.pdf';
    pdf.title = '下载简体中文版 PDF';
    pdf.setAttribute('aria-label', pdf.title);
    pdf.textContent = 'PDF';
    pdf.download = 'write-you-a-haskell-zh-CN.pdf';
    toolbar.prepend(pdf);
  }
  const help = document.querySelector('#mdbook-help-popup');
  if (help) {
    help.querySelector('h2').textContent = '键盘快捷键';
    const actions = ['切换章节', '搜索全书', '显示帮助', '关闭帮助'];
    help.querySelectorAll('p').forEach((p, i) => {
      const [first, second] = p.querySelectorAll('kbd');
      if (first && actions[i]) {
        p.replaceChildren('按 ', first, ...(second ? [' 或 ', second] : []), ' ' + actions[i]);
      }
    });
  }
})();
