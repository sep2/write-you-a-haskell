<p align="center">
  <a href="https://sep2.github.io/write-you-a-haskell/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="img/logo-dark.svg">
      <img src="img/logo.svg" alt="Haskell 标志"/>
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://sep2.github.io/write-you-a-haskell/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="img/title-dark.svg">
      <img src="img/title.svg" alt="Write You a Haskell"/>
    </picture>
  </a>
  <br/>
  <strong>简体中文版</strong> · 从零开始构建现代函数式语言编译器
  <br/>
  <a href="https://www.stephendiehl.com">Stephen Diehl</a> 著
</p>

<p align="center">
  <a href="https://sep2.github.io/write-you-a-haskell/"><strong>在线阅读</strong></a> ·
  <a href="https://sep2.github.io/write-you-a-haskell/write-you-a-haskell.pdf"><strong>下载 PDF</strong></a> ·
  <a href="https://github.com/sep2/write-you-a-haskell/tree/zh-CN/book/src">译文源码</a> ·
  <a href="https://sdiehl.github.io/write-you-a-haskell/">英文原书</a>
</p>

《Write You a Haskell》带你用 Rust 为 Fun 写一个编译器。Fun 是一门受 Haskell 启发的函数式语言，采用严格求值，支持类型推断、模式匹配和 type class。

为什么 `1 + 2 * 3` 算出来是 `7`，而不是 `9`？前六章从一个小计算器讲起，带你理解语法分析、求值和类型推断。从第 7 章起，我们逐步扩展 Fun 的编译器，直到能用 LLVM 生成本机代码。第 7 至 24 章各自保留了一个完整版本，方便你边读边运行，也可以对照上一章，看看代码改了什么。

## 目录

### 第一部分：基础

| 章 | 内容 | 随书代码 |
| ---: | :--- | :--- |
| 1 | [引言](https://sep2.github.io/write-you-a-haskell/ch01-introduction.html) | — |
| 2 | [语法分析](https://sep2.github.io/write-you-a-haskell/ch02-parsing.html) | [`ch02_calc`](crates/ch02_calc) |
| 3 | [λ 演算](https://sep2.github.io/write-you-a-haskell/ch03-lambda.html) | [`ch03_lambda`](crates/ch03_lambda) |
| 4 | [简单类型 λ 演算](https://sep2.github.io/write-you-a-haskell/ch04-stlc.html) | [`ch04_stlc`](crates/ch04_stlc) |
| 5 | [求值](https://sep2.github.io/write-you-a-haskell/ch05-evaluation.html) | [`ch05_eval`](crates/ch05_eval) |
| 6 | [Hindley–Milner 类型推断](https://sep2.github.io/write-you-a-haskell/ch06-hindley-milner.html) | [`ch06_poly`](crates/ch06_poly) |

### 第二部分：前端

| 章 | 内容 | 随书代码 |
| ---: | :--- | :--- |
| 7 | [Fun 的设计](https://sep2.github.io/write-you-a-haskell/ch07-fun.html) | [`ch07_fun`](crates/ch07_fun) |
| 8 | [布局规则与语法分析器的扩展](https://sep2.github.io/write-you-a-haskell/ch08-layout.html) | [`ch08_layout`](crates/ch08_layout) |
| 9 | [Renamer](https://sep2.github.io/write-you-a-haskell/ch09-renamer.html) | [`ch09_rename`](crates/ch09_rename) |
| 10 | [带类型的 Core 与 Core Lint](https://sep2.github.io/write-you-a-haskell/ch10-typed-core.html) | [`ch10_core`](crates/ch10_core) |
| 11 | [数据类型与模式匹配](https://sep2.github.io/write-you-a-haskell/ch11-datatypes.html) | [`ch11_data`](crates/ch11_data) |
| 12 | [记录](https://sep2.github.io/write-you-a-haskell/ch12-records.html) | [`ch12_records`](crates/ch12_records) |
| 13 | [kind 与类型构造器](https://sep2.github.io/write-you-a-haskell/ch13-kinds.html) | [`ch13_kinds`](crates/ch13_kinds) |
| 14 | [type class](https://sep2.github.io/write-you-a-haskell/ch14-type-classes.html) | [`ch14_classes`](crates/ch14_classes) |
| 15 | [Monad、do 记法与 IO](https://sep2.github.io/write-you-a-haskell/ch15-io.html) | [`ch15_io`](crates/ch15_io) |
| 16 | [模式匹配的编译](https://sep2.github.io/write-you-a-haskell/ch16-pattern-compilation.html) | [`ch16_match`](crates/ch16_match) |
| 17 | [Prelude 与自动派生](https://sep2.github.io/write-you-a-haskell/ch17-prelude.html) | [`ch17_prelude`](crates/ch17_prelude) |

### 第三部分：后端

| 章 | 内容 | 随书代码 |
| ---: | :--- | :--- |
| 18 | [ANF 与 join point](https://sep2.github.io/write-you-a-haskell/ch18-anf.html) | [`ch18_anf`](crates/ch18_anf) |
| 19 | [闭包转换](https://sep2.github.io/write-you-a-haskell/ch19-closures.html) | [`ch19_closure`](crates/ch19_closure) |
| 20 | [数据表示与运行时](https://sep2.github.io/write-you-a-haskell/ch20-runtime.html) | [`ch20_runtime`](crates/ch20_runtime) |
| 21 | [LLVM 代码生成](https://sep2.github.io/write-you-a-haskell/ch21-llvm.html) | [`ch21_llvm`](crates/ch21_llvm) |
| 22 | [JIT 与 REPL](https://sep2.github.io/write-you-a-haskell/ch22-jit.html) | [`ch22_jit`](crates/ch22_jit) |
| 23 | [优化](https://sep2.github.io/write-you-a-haskell/ch23-optimization.html) | [`ch23_optimize`](crates/ch23_optimize) |
| 24 | [精确式垃圾回收器](https://sep2.github.io/write-you-a-haskell/ch24-garbage-collection.html)（选读） | [`ch24_gc`](crates/ch24_gc) |
| 25 | [未来的工作](https://sep2.github.io/write-you-a-haskell/ch25-future-work.html) | — |

### 附录与参考文献

- [附录 A　表层语法](https://sep2.github.io/write-you-a-haskell/appendix-a-syntax.html)
- [附录 B　类型规则](https://sep2.github.io/write-you-a-haskell/appendix-b-typing.html)
- [附录 C　中间表示](https://sep2.github.io/write-you-a-haskell/appendix-c-ir.html)
- [附录 D　运行时 ABI](https://sep2.github.io/write-you-a-haskell/appendix-d-runtime.html)
- [附录 E　诊断信息索引](https://sep2.github.io/write-you-a-haskell/appendix-e-diagnostics.html)
- [参考文献](https://sep2.github.io/write-you-a-haskell/bibliography.html)

## 运行第一个例子

译文和中文排版配置在 [`zh-CN` 分支](https://github.com/sep2/write-you-a-haskell/tree/zh-CN)，`main` 保留英文正文。安装 Rust 后，先试试[第 2 章](https://sep2.github.io/write-you-a-haskell/ch02-parsing.html)的计算器，无须安装 LLVM：

```sh
git clone --branch zh-CN https://github.com/sep2/write-you-a-haskell.git
cd write-you-a-haskell/crates/ch02_calc
cargo run -q -- run tests/programs/precedence.fun
cargo run -q -- dump --pass=parse tests/programs/precedence.fun
cd ../..
```

第一条 `cargo` 命令算出 `7`，第二条打印语法树 `(+ 1 (* 2 3))`。从树上可以看出，整个 `2 * 3` 是加法的右操作数，所以先算乘法，再加 `1`。

## 构建中文版

按[构建说明](https://github.com/sep2/write-you-a-haskell/blob/zh-CN/BUILDING.md)准备环境后，在 `zh-CN` 分支的仓库根目录运行：

```sh
just bootstrap
just pdf
```

- 网页版：`book/build/html/index.html`。只需网页版时，用 `just book` 代替 `just pdf`。
- PDF 版：`build/write-you-a-haskell.pdf`。

构建书籍不需要 LLVM。要构建全部章节的编译器和运行时，请先安装 LLVM 22 和 Boehm GC，再运行 `just build`。

## 参与翻译与审校

发现错译或示例与说明不符？请注明章节、原句和建议改法。提交译文修改时，请以本仓库的 `zh-CN` 分支为目标，修改 [`book/src`](https://github.com/sep2/write-you-a-haskell/tree/zh-CN/book/src) 下的 Markdown 文件。附录 E 由[诊断索引脚本](https://github.com/sep2/write-you-a-haskell/blob/zh-CN/scripts/error-index.py)生成。

- [翻译指南](TRANSLATION_GUIDE.md)：术语取舍、翻译示例和审校流程。
- [译校说明](https://github.com/sep2/write-you-a-haskell/blob/zh-CN/TRANSLATION_NOTES.md)：术语表、源码版本和原文与实现的差异。

## 原作与许可

本译本以 Stephen Diehl 的[英文原著](https://sdiehl.github.io/write-you-a-haskell/)为底稿（[源码版本 `51b8b27`](https://github.com/sdiehl/write-you-a-haskell/tree/51b8b27d8869f4e9ffe2638eadd2527576faa3e1)），翻译了正文、图表、练习和附录，并调整了中文排版。正文、原图及其译文采用 [CC BY-SA 4.0](LICENSE-PROSE)，随书代码采用 [MIT 许可](LICENSE)。
