# 《Write You a Haskell》简体中文版 · 译校说明

原著：Stephen Diehl，[英文版](https://sdiehl.github.io/write-you-a-haskell/)。底稿为 [51b8b27d8869f4e9ffe2638eadd2527576faa3e1](https://github.com/sdiehl/write-you-a-haskell/tree/51b8b27d8869f4e9ffe2638eadd2527576faa3e1)。本版按[翻译指南](TRANSLATION_GUIDE.md)翻译了[全书](book/src/SUMMARY.md)的 25 章、附录 A–E、图表、语法说明、练习和延伸阅读介绍，调整了中文排版和构建工具。编译器、示例程序、命令、输出和文献原题沿用英文版。原文、原图及其译文采用 [CC BY-SA 4.0](LICENSE-PROSE)，代码采用 [MIT](LICENSE)。

## 阅读与构建

[在线阅读简体中文版](https://sep2.github.io/write-you-a-haskell/) · [下载中文版 PDF](https://sep2.github.io/write-you-a-haskell/write-you-a-haskell.pdf)

[第 1 章](book/src/ch01-introduction.md)里的克隆命令和在线阅读地址指向英文原书。要构建中文版，请在本仓库的 `zh-CN` 分支下，按 [BUILDING.md](BUILDING.md) 准备环境，然后运行：

```sh
just bootstrap
just pdf
```

- 打开 `book/build/html/index.html` 阅读网页版。仅构建网页可用 `just book`。公式使用本地 KaTeX 样式和字体。
- 打开 `build/write-you-a-haskell.pdf` 阅读印刷版。`just bootstrap` 会下载指定版本的 Noto CJK SC 字体，许可见 [pdf/fonts](pdf/fonts/README.md)。纸张尺寸、左右页、奇数页开章和章间留白沿用原版，页码可能不同。
- GitHub Pages 从 `gh-pages` 分支的根目录发布。更新译文后，在 `zh-CN` 分支运行 `just site`，将 `book/build/html/` 下的内容（包括 `.nojekyll` 和 PDF）同步到 `gh-pages`，再提交并推送该分支。请勿直接编辑生成的网页。
- 附录 E 的中文释义在 [scripts/error-index.py](scripts/error-index.py)。脚本同时核对错误码和英文释义。更新后运行 `python3 scripts/error-index.py` 重新生成附录，再运行 `python3 scripts/check_book.py`。
- 全书保留英文版各节的锚点。同一个 `#theory` 在不同 HTML 文件中各指向本章的“原理”；合并成 PDF 前，构建工具给这些锚点加上章节文件名。

## 术语记录

首次讲解的位置指首次用具体例子说明该概念的地方，不包括章节导览。名称用英文，解释动作时用中文。例句是用法示例，不是新增的正文。

| 概念与写法 | 从哪里读起 | 用法和边界 |
| :--- | :--- | :--- |
| call-by-value、call-by-name、call-by-need；thunk | [第 1 章](book/src/ch01-introduction.md#why-not-laziness)、[第 5 章](book/src/ch05-evaluation.md#theory) | “先求出实参的值”“用到时才求值”。延迟计算不保证后面能复用结果。 |
| token；语法分析器 | [第 2 章](book/src/ch02-parsing.md) | “词法分析器把输入拆成一串 token。”分析器的名字 Pratt、LALRPOP 不译。 |
| binder；绑定；代换 | [第 3 章](book/src/ch03-lambda.md#why-de-bruijn-indices) | “最近的 binder 编号为 0。”binder 是引入名字的位置，不是变量的每一次出现。文法中写 λ，叙述中也称 lambda 表达式。 |
| continuation；join point | [第 5 章](book/src/ch05-evaluation.md)、[第 16 章](book/src/ch16-pattern-compilation.md)、[第 18 章](book/src/ch18-anf.md) | “把还没做完的事记在 continuation 里。”join point 是可以跳转到的局部目标，不一定是一个函数。 |
| 单型；type scheme；主类型；合一；occurs check | [第 6 章](book/src/ch06-hindley-milner.md#theory) | “每次查找都要重新实例化 type scheme。”类型变量可以泛化；已经给定的单型不能随处重新选择。 |
| 源码区间；operator section | [第 7 章](book/src/ch07-fun.md)、[第 8 章](book/src/ch08-layout.md) | “报错时标出相关的源码区间。”讲 `(1 +)` 这样的表达式时用 operator section；讲书的结构时 section 是“小节”。 |
| Renamer；Core；elaboration；Core Lint | [第 9 章](book/src/ch09-renamer.md)、[第 10 章](book/src/ch10-typed-core.md) | “Renamer 为绑定分配唯一标识。”“编译器在 elaboration 阶段补上类型实参。”普通的改名、转换和一致性检查用中文。 |
| 名义记录类型；kind | [第 12 章](book/src/ch12-records.md)、[第 13 章](book/src/ch13-kinds.md) | “`Maybe` 的 kind 是 `* -> *`。”堆对象布局中的 kind 只是对象类别。 |
| type class；实例；字典；证据；Monad | [第 14 章](book/src/ch14-type-classes.md)、[第 15 章](book/src/ch15-io.md) | “用字典作为满足约束的证据。”`Monad` 指声明时用行内代码，讲 Monad 定律时不用。 |
| 守卫；见证模式；自动派生；Prelude | [第 11 章](book/src/ch11-datatypes.md)、[第 16 章](book/src/ch16-pattern-compilation.md)、[第 17 章](book/src/ch17-prelude.md) | “用见证模式说明遗漏了哪些输入。”第 23 章里的见证用来解释为什么保留某个定义。 |
| ANF；Flat；元数；部分应用（PAP） | [第 18 章](book/src/ch18-anf.md)、[第 19 章](book/src/ch19-closures.md) | “把捕获的值放进闭包。”这里的元数看语法上的形参，不是数类型里的箭头。 |
| 机器字；有效载荷；快速入口；慢速入口 | [第 20 章](book/src/ch20-runtime.md)、[第 21 章](book/src/ch21-llvm.md) | “地址指向对象头，不是第一个字段。”word 在 ABI 里是机器字，在一般叙述中按语境处理。 |
| JIT；REPL；本机代码；可达性 | [第 21 章](book/src/ch21-llvm.md)、[第 22 章](book/src/ch22-jit.md)、[第 23 章](book/src/ch23-optimization.md) | “REPL 默认使用 JIT。”区分解释执行、即时编译与生成本机可执行文件。 |
| 精确式 GC；影子栈；根；活跃、存活 | [第 24 章](book/src/ch24-garbage-collection.md) | “用影子栈登记根所在的内存区间。”区分活跃的变量和仍然存活的堆对象。 |

### 代码框里的文字图

这些图使用空格对齐，属于原书代码块，逐字保留。相应的中文说明如下：

- 第 3 章：`scope, nearest first` 表示作用域按由近及远的顺序排列，`index` 是索引。`apply the S rule` 和 `apply the K rule` 分别指应用 S、K 的归约规则。
- 第 20 章与附录 D：`Value word` 是表示值的机器字，`low bit` 是最低位，`Heap value` 是堆上的值。`header` 是对象头，`payload` 是有效载荷。`size`、`tag`、`kind` 分别表示大小、构造器标签和对象类别。`argument count` 表示实参数量，`slow entry address` 是慢速入口的地址，`arity` 是元数，`capture` 是捕获的值，`byte length` 是字节数。
- 第 24 章：从 `from-space` 把对象复制到 `to-space`。图中依次是旧对象、已扫描的对象、已复制但尚未扫描的对象，以及空闲空间。`scan` 和 `free` 是两条边界，不能互换。

## 对照源码的译校记录

以下是译校时对照**对应章节**代码得到的说明，不是作者新增的论断。引号或斜体内的英文片段可用于在底稿中查找原句。概括性的讲法仍按作者的论证翻译；当原文与这次提交的实现有出入时，以这里的记录区分两者，不把改写过的实现细节冒充原文。

### 例子和实现的适用范围

- **第 3–6 章。** *before entering K's body* 指第二个参数对应的内层函数体（`ch03_lambda/src/eval.rs`）。第 4 章箭头右侧确实递归到 `Type`（`ch04_stlc/src/parser.lalrpop`）。第 5 章 *behaves as* 说的是不动点的展开规律；`eval.rs` 和 `cek.rs` 传递递归引用，并不照抄展开后的表达式。`ast.rs` 的 `recursive` 在构造时就检查右侧。两台严格求值器应当就程序的结果和错误达成一致，但燃料单位不同。第 6 章 *lowers every metavariable* 对应 `ch06_poly/src/union_find.rs` 的 `occurs_and_lower`，取两个层级中较小的一个，不会把更外层的变量移到内层。
- **第 7–9 章。** *Each pass* 说的是主流程，`ch07_fun/src/main.rs` 另外调用可选的 `lint`。未使用的顶层绑定出错时，`run` 不会给出 `main` 的最终结果，这不等于它从未算出过这个值。第 8 章所说的默认优先级 9 是 `default_fixity` 的兜底规则，内置运算符另有预设。第 9 章的 *add … `main = id (even 4)`* 需要替换原有入口，而不是重复定义。`ch09_rename/src/typecheck.rs` 的 `group` 逐个推断并合一，等整组处理完才泛化。
- **第 12–15 章。** `f . g` 的说明讨论点号的语法分类，并不保证运算符已有定义。第 13 章 *without requiring either to be a value type* 是说合一算法的一般能力；具体到 `a = Int`，两边的 kind 仍是 `*`。第 14 章 `E0230` 的例子针对本层的歧义，含外层变量的约束可以留给外层处理；*before the user's scope* 说的是作用域顺序，不是解析文件的顺序。第 15 章的模式失败会调用 `error`，`ch15_io/src/rename.rs` 中 `DoFail` 按名字查找它，默认的运行时错误行为以没有同名绑定遮蔽它为前提。
- **第 16–19 章。** `Compiler::compile` 为带守卫的子句生成失败时使用的 join point。`usefulness.rs` 用相邻行的源码区间是否相同来识别要抑制的重复警告。第 17 章 `derive::derive` 与收集 type class 之间还有 `data::collect`。第 17、18 章的一致性检查描述的是检查器职责，并不表示每次编译默认启用。第 18 章 *fresh join parameter* 是新引入的形参，不一定重新分配标识；行为保持要求也不等于执行步数相同。第 16 章的 256 KiB 栈和布尔模式枚举测试见 `ch16_match/tests/matches.rs`，第 19 章百万次尾调用的 Flat 测试在 `ch19_closure/tests/anf.rs` 的 `flat_tail_calls_and_lint`。
- **第 20–24 章。** 慢速入口的 *exactly that arity's arguments* 限定本次调用的实参数量，不是底层缓冲区的长度。第 21 章顶层函数的空环境指已知的直接调用；构造器字段数量可对照 `ch21_llvm/src/core_lint.rs`。第 22 章 `action_query` 插入的是未限定的 `print`，可被首个声明块中的同名定义遮蔽。`prepare` 对后加的 Prelude 遮蔽有检查，但 `undefined` 是特殊简写，`prelude.fun` 定义的是 `_undefined`，不能把这个检查当作所有名称解析都不变的证明。第 23 章原生数值存储的讨论针对直接生成指令的原语，走运行时 ABI 的调用仍传递机器字。第 24 章的 *Each generated function* 在 `llvm/control.rs` 中对应执行 Flat 主体的函数，不涵盖全部辅助入口。

### 原书措辞和本次提交的差别

| 章 | 原文定位 | 源码与核对结果（路径相对于 `crates/`） |
| :--- | :--- | :--- |
| 8 | *remain direct arithmetic nodes when unshadowed* | `ch08_layout/src/fixity.rs` 中 `resolve` 收集整个文件中的同名绑定。即使某处按词法作用域并未被遮蔽，`binary` 也可能生成普通应用节点。 |
| 9 | *lowest reachable index still active on the search stack* | `ch09_rename/src/scc.rs` 的 `visit` 区分搜索树边和指向已访问的栈中顶点的边。后一种用 `index[w]` 更新，不是取所有可达顶点的最小编号。 |
| 10 | *before runtime*；*evaluated operands*；*binder annotations* | `ch10_core/src/core.rs` 的 `Prim` 存操作数表达式；`eval.rs` 在执行时求出操作数并跳过类型节点，显式擦除是后面的阶段。`core_lint.rs` 对照环境核对的是引用处的标注，对 binder 还另做良构性和唯一性检查。 |
| 11 | *A single equation containing only variable patterns* | `ch11_data/src/desugar.rs` 的 `equations` 走简化路径还要求等式不带守卫。 |
| 12 | *fresh field type*；*reports a type with no such field* | `ch12_records/src/typecheck.rs` 中投影新建字段类型变量，更新则使用已推断的类型。`solve_field` 对唯一候选直接合一，失败时不一定是 `E0244`。 |
| 14 | *The small immutable map* | `ch14_classes/src/classes.rs` 的 `by_instance`、`match_type` 用局部的可变 `BTreeMap` 逐项插入匹配结果。它只在这次查找中使用，但并非不可变。 |
| 16 | *literally `True`*；*a finite set of tested literals*；*equality of positive and negative zero* | `ch16_match/src/usefulness.rs` 的 `covers` 还接受已知为真的全局引用。整数和字符实际用有限的 `i64` 与 `char` 表示，算法仍保留默认路径。`primitives.rs` 的 `DblEq` 比较浮点值，但 `match_compile.rs` 在此之前按 `core.rs` 的 `Double(u64)` 位模式特化，不能仅据浮点比较就断定多列匹配对正负零始终等价。 |
| 21、22 | *Calls crossing between `tailcc` and the C runtime are explicitly `notail`.* | `ch21_llvm/src/llvm/values.rs` 的通用 `call` 设置此标记，直接生成的分配调用等却没有同样的显式标记。第 22 章具体讨论的 `apply` 路径会经过 `ch22_jit/src/llvm/values.rs` 的 `call`。未显式标记不等于一定生成尾调用。 |
| 23 | *one discovery edge for each retained binding* | `ch23_optimize/src/reach.rs` 为根记录保留理由，根没有发现它的前驱边。缺失或矛盾的证据属于内部错误，也不表示一致性检查穷举了所有矛盾。 |
| 24 | *live data and the pending allocation would occupy more than half of it* | `ch24_gc/rt/src/copying.rs` 的 `allocate` 在容量不足触发回收后，按 `2 * live + words > capacity` 判断，而原句对应 `2 * (live + words) > capacity`。例如容量 8192、存活 4095、申请 2 个机器字时，前式不成立，后式成立。 |
