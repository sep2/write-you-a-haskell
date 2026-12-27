#import "template/book.typ": book, callout, chapter, part
#show: book
#page(header: none, footer: none)[
  #set align(center)
  #v(1.2in)
  #image("img/haskell-logo.svg", width: 1.9in)
  #v(0.5in)
  #text(
    font: ("Libertinus Sans", "Noto Sans CJK SC"),
    size: 36pt,
    weight: "bold",
  )[Write You a Haskell]
  #v(0.5in)
  #text(size: 13pt)[从零开始构建现代函数式语言编译器]
  #v(0.9in)
  #text(size: 16pt)[Stephen Diehl 著]
  #v(0.5in)
  #text(size: 12pt)[简体中文版]
]
#page(header: none, footer: none)[
  #v(2in)
  #text(size: 24pt)[Write You a Haskell]
  #parbreak()
  简体中文版
]
#page(header: none, footer: none)[
  #v(1fr)
  Copyright © 2014-2026 Stephen Diehl.

  #set par(first-line-indent: 0pt)
  #link("https://sdiehl.github.io/write-you-a-haskell/")[英文原书：Write You a Haskell]（Stephen Diehl 著）\
  #link("https://github.com/sdiehl/write-you-a-haskell/tree/51b8b27d8869f4e9ffe2638eadd2527576faa3e1")[源码版本：51b8b27d8869f4e9ffe2638eadd2527576faa3e1]

  简体中文版翻译了正文、图表和附录，并调整了中文排版。

  正文、原图及其译文：#link("https://creativecommons.org/licenses/by-sa/4.0/")[CC BY-SA 4.0]（署名—相同方式共享）。\
  代码：MIT 许可。字体：SIL 开放字体许可。
]
#[
  #set par(leading: 0.56em)
  #outline(depth: 1, title: [目录])
]
#include "../build/pdf/body.typ"
#pagebreak(to: "odd")
#bibliography("../book/refs.bib", style: "chicago-author-date", title: [参考文献], full: true)
