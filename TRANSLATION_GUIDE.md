# 《Write You a Haskell》简体中文翻译指南

**像一位熟悉 Haskell 和 Rust 的程序员那样，用中文给读者讲编译器。** 读者不看英文原文也能跟上推导，转去读源码、文档和论文时，又能认出书里讲过的概念。

翻译一段话，分三步：

1. **读懂。** 连同前后的代码、公式和例子一起读。作者在回答什么问题？结论在什么条件下成立？
2. **讲清。** 暂时不看英文，想想你会怎样用中文把这个例子讲给另一位程序员听。保留领域里惯用的英文术语，句子按中文习惯组织。
3. **核对。** 回到原文，逐项检查条件、因果、执行顺序和结论。可以换说法，不能换论点。

## 1. 怎么判断一个词要不要翻译

术语表约定的是**概念的写法**，不是单词的替换规则。先看这个词在句中指什么，再查第 2 节。遇到新词，按下面的顺序判断。

1. **代码和专名原样保留。** 命令、路径、标识符、选项和实际输出一字不改。语言、工具、算法和形式系统用原名，如 Fun、Rust、LLVM、Algorithm W、System F。
2. **领域里习惯用英文讨论的概念，保留英文。** 例如 kind、type class、continuation、occurs check。保留完整术语，不把 type class 拆成“类型 class”，也不因为有中文译名就在后文改用中文。
3. **中文读者熟悉的基础概念，直接用中文。** 写“编译器”“闭包”“类型推断”“模式匹配”，不必逐个附上英文。一个词是不是专业术语，不能单独决定它该用哪种语言。
4. **普通叙述按中文习惯重写。** 动作、因果、条件和说明用中文表达。*Compare two snapshots* 可以写成“对照两个版本的代码”，而不是“比较两个 snapshot”。

第一次正式讲解一个陌生术语时，结合原文的例子说明它解决什么问题。比如“函数返回后，接下来还要做什么？这部分工作就是 continuation。”后文直接用 continuation，不反复加括号，也不在几个译名之间来回切换。目录里提前出现的术语不必当场解释。

## 2. 本书常用词与术语

保留英文时，只保留表达概念所需的部分。例如 *type class instance* 写成“type class 的实例”，*perform an occurs check* 写成“做一次 occurs check”。中文里通常用英文单数形式，如“两个 join point”。代码中的名称、大小写和单复数一律不改。

### 工程与日常叙述

| 英文 | 推荐写法 | 使用说明 |
| --- | --- | --- |
| repository / workspace | 代码仓库（仓库）／工作区 | `--workspace` 等命令行选项不变。 |
| snapshot / diff | 快照、某一阶段的完整版本／代码差异、改动 | 讲阅读方法时，可直接写“对照上一章，看看改了什么”。 |
| build / build system / toolchain | 构建／构建系统／工具链 | `just build` 原样保留。 |
| command runner / recipe | 命令执行工具／任务 | 例如：“`just` 用来执行仓库里预先定义好的任务。” |
| package / crate | 软件包、包／crate | Rust 中两者不是同一概念。首次出现可写“Rust 的编译单元 crate”。 |
| source file / source tree | 源文件／源码目录结构 | source language 则是“源语言”。 |
| implementation / feature | 实现、实现方式／功能、语言特性 | 能直接说“怎么写”“加了什么”，就不必堆名词。 |
| release / dependency / regression test | 发布版本／依赖项／回归测试 | 界面中需要按名称查找的标签可保留原文。 |

### 保留英文的领域术语

下表中的写法适用于正文、标题、目录、图表和练习。讲概念用普通字体，引用代码中的具体名称才用反引号。

| 推荐写法 | 使用说明 |
| --- | --- |
| kind / type class | 区分 type（类型）和 kind。写“类型构造器的 kind”“为这个 type class 定义实例”。普通叙述中的 *a kind of error* 仍译为“一类错误”。 |
| Monad | 讲概念时写“Monad 定律”；指 Prelude 中的具体声明时写“`Monad` 的实例”。 |
| operator section | 可以用 `(40 +)` 说明：只给出一个操作数，就得到了一个等着接收另一个操作数的函数。 |
| occurs check | 例如，把 `a` 和 `a -> b` 合一时，occurs check 会失败，因为 `a` 本身就出现在 `a -> b` 里。 |
| continuation / join point | 前者指接下来要做的计算，后者是控制流可以跳转到的局部目标。不要把两者混为一谈。 |
| ANF | 首次讲解可写“ANF（A-normal form）”，此后用 ANF。第 18 章标题写“ANF 与 join point”。 |
| Renamer | 指本书的编译阶段或组件时用 Renamer；描述动作仍写“给变量改名”“解析名称引用”。 |
| GC | 讲具体回收器或机制时用“Boehm GC”“精确式 GC”“复制式 GC”。描述动作时可以说“回收不再使用的对象”。 |

### 通常用中文的基础概念

| 英文 | 推荐写法 |
| --- | --- |
| compiler / interpreter / code generator | 编译器／解释器／代码生成器 |
| functional language / functional compiler | 函数式语言／函数式语言编译器 |
| native code / machine code / runtime | 本机代码／机器码／运行时 |
| compiler pass / compiler pipeline | 编译阶段／编译流程 |
| input language / output language | 输入语言／输出语言 |
| parsing / parser / syntax | 语法分析／语法分析器／语法 |
| expression / function / argument / parameter | 表达式／函数／实参／形参 |
| value / computation / evaluation | 值／计算／求值 |
| binding / scope / closure | 绑定／作用域／闭包 |
| strict evaluation / lazy evaluation | 严格求值／惰性求值 |
| type / type inference / type checking | 类型／类型推断／类型检查 |
| type constructor / type variable | 类型构造器／类型变量 |
| algebraic data type / nominal record | 代数数据类型／名义记录类型 |
| pattern matching / type generalization | 模式匹配／类型泛化 |
| abstract syntax tree / intermediate representation | 抽象语法树（AST）／中间表示（IR） |
| garbage collection / garbage collector | 泛指时写“垃圾回收／垃圾回收器”，具体名称见上表。 |

### 同一个词，先分清语境

| 原文 | 推荐写法 | 判断依据 |
| --- | --- | --- |
| the kind of `Maybe` / this kind of error | `Maybe` 的 kind／这类错误 | 前者是类型系统中的概念，后者只是分类。 |
| a type class / the `Eq` class | 一个 type class／`Eq` 这个 type class | 这里的 class 不是面向对象语言中的“类”。 |
| the Renamer / rename a bound variable | Renamer／给绑定变量改名 | 组件名保留英文，动作直接用中文说。 |
| a Rust reference / a reference to a paper | Rust 中的引用／文献引用 | 同样写作“引用”，也要让读者看出引用的是什么。 |

### 其他常用术语

| 英文 | 译法与语境 |
| --- | --- |
| lexer / token / source span | 词法分析器／词元／源码区间。说“诊断信息标出了哪段源码”也可以。 |
| layout / fixity | 布局规则／运算符的优先级和结合性。 |
| term / binder / substitution | 项／绑定者／代换。绑定者引入名字，绑定则建立对应关系。 |
| normal form / normal order / reduction | 范式／正则序／归约。de Bruijn 索引中的人名保留原拼法。 |
| type scheme / monotype / principal type | 类型方案／单型／主类型。不要把单型和单态性混用。 |
| unification / instantiation | 合一／实例化。 |
| elaboration / lint | 细化／一致性检查。讲细化的具体步骤时，可以说“把隐含的类型实参和字典显式写进 Core”。 |
| evidence / witness / dictionary | 证据／见证／字典。模式覆盖分析中的见证可以是一个具体的反例。 |
| guard / clause / exhaustiveness | 守卫／子句／穷尽性。模式匹配的 scrutinee 是待匹配的表达式或值。 |
| unit value / deriving | 单元值／自动派生。 |
| closure conversion / tail call | 闭包转换／尾调用。 |
| arity / saturated / oversaturated call | 元数／饱和（实参齐备）／过饱和调用。先说明实参够不够，再给出术语。 |
| machine word / immediate / payload | 机器字／立即值／有效载荷。 |
| live / root / shadow stack | 活跃（变量）、存活（对象）／根或根引用／影子栈。 |
| oracle / cost model | 在本书中通常指用来比对结果的参考实现／成本模型。 |

### 需要保留英文或首次说明的术语

- **专名与记号**：Fun、Core、System F、Algorithm W、LLVM、Hindley–Milner 等保留原文。例如“把程序转换成 Core”，不要写成“把程序转换成核心”。
- **缩写**：AST、IR、JIT 等首次讲解时可写“抽象语法树（AST）”“中间表示（IR）”“即时编译（JIT）”，之后直接用缩写。不要在一段话里集中展开所有缩写。
- **求值策略**：首次对比时可写“call-by-value（按值调用）”“call-by-name（按名调用）”“call-by-need（按需调用）”。后文保留英文名称，用中文解释各自的求值时机和共享方式。call-by-push-value 首次写作 call-by-push-value（CBPV），后文用 CBPV。
- **容易误解的术语**：可写“把暂时不执行的计算封装成一个 thunk”。若 `thunk` 和 `force` 是演算中的操作名，按原文保留。不要暗示 thunk 一定会缓存结果。

## 3. 句子怎么写

- **保留作者的口吻。** 作者谈个人经历或取舍时用“我”，带读者动手时用“我们”，给读者建议时用“你”。不要把“我更愿意……”写成“必须……”。
- **先讲清动作，再引入术语。** 能写“让两个解释器运行同一个程序，比较它们的输出”，就不要写“进行跨执行引擎的输出一致性比较”。
- **按推理顺序拆句。** 一句话里既有前提，又有操作和结果，可以分开讲。条件要紧跟它限制的步骤，别让读者读到句末才知道前面说的是哪种情况。
- **说清谁做了什么。** 能写“类型检查器拒绝了这个程序”，就不写“这个程序被类型检查器所拒绝”。如果“它”既可能指编译器，也可能指解释器，就再写一次名称。
- **把修饰语改成动作。** 与其说“由编译器生成的用于保存捕获变量的结构体”，不如说“编译器生成一个结构体，用它保存捕获的变量”。不要为了缩短句子而删掉作者的例子、比喻或幽默。
- **准确保留限定条件。** 分清“可能”和“一定”、“可以”和“必须”、“默认”和“可选”。不要把“这些例子的结果相同”写成“证明了编译器正确”。
- **按语境翻译。** 本书里的 *translation* 常指程序表示之间的“转换”，不是自然语言的“翻译”。*Run an earlier snapshot* 可以写成“运行较早的版本”，不必写成“运行一个更早的快照”。

### 例一：不要把普通名词留在英文里

> 原文：A compiler becomes easier to understand when each transformation has a small input language and a small output language.
>
> 避免：如果每一步转换的 input language 和 output language 都很小，compiler 就容易理解多了。
>
> 推荐：如果每一步转换所涉及的输入语言和输出语言都足够简单，整个编译器就容易理解多了。

### 例二：保留需要对照代码的名称，其余用中文表达

> 原文：From Chapter 7 onward each crate is a complete snapshot of the same compiler. Read a chapter together with its diff.
>
> 推荐：从第 7 章起，每一章都有一个独立的 crate，里面是同一个编译器在这一阶段的完整实现。读每一章时，不妨对照上一章的代码，看看改了什么。

### 例三：保留技术含义，不照搬英文句法

> 原文：Forcing an ordinary thunk twice can run its computation twice.
>
> 推荐：如果对同一个普通 thunk 强制求值两次，里面的计算就可能执行两次。

这里的“同一个”和“可能”都很重要。前者说明讨论的是共享与否，后者避免把可能发生的行为写成必然结果。

### 例四：保留术语，用中文讲清它们之间的关系

> 原文：Class parameters may have higher kinds. A method `unwrap :: f a -> a` gives its class parameter `f` kind `* -> *`.
>
> 过度翻译：类型类的形参可以有高阶种类。方法 `unwrap :: f a -> a` 赋予类型类形参 `f` 种类 `* -> *`。
>
> 英文过多：type class 的 parameter 可以有 higher kind。比如 method `unwrap :: f a -> a` 中，parameter `f` 的 kind 是 `* -> *`。
>
> 推荐：type class 的参数也可以有高阶 kind。比如，从方法签名 `unwrap :: f a -> a` 就能看出，参数 `f` 的 kind 是 `* -> *`。

这里保留 type class 和 kind，读者可以直接对照 Haskell 文档。至于 *gives*，句子讲的是如何从方法签名看出 `f` 的 kind，不必照字面译成“赋予”。

### 例五：先读懂推导，再决定怎么断句

> 原文（第 6 章）：A variable can be solved by a type only if it does not occur inside that type. Without this occurs check, self-application would require an infinite type.
>
> 直译：一个变量只有在不出现在某个类型内部时，才能被该类型求解。没有这个出现检查，自应用将需要一个无穷类型。
>
> 推荐：要用某个类型作为类型变量的解，得先检查这个类型里有没有该变量。如果有，就不能用它作解。这一步叫作 occurs check。要是省了这一步，碰到函数应用于自身的情况，就得引入无穷类型。

这里的 *only if* 表示必要条件。不能反过来写成“只要这个变量没出现，就一定能合一”。原文说的是类型必须是无穷的，也不能改成“类型推断器会陷入死循环”。

## 4. 源文件与排版

以[原书仓库](https://github.com/sdiehl/write-you-a-haskell)中的 Markdown 为翻译底稿，以对应版本的英文 PDF 为版式参考。第 1 章的源文件是 [`book/src/ch01-introduction.md`](https://github.com/sdiehl/write-you-a-haskell/blob/main/book/src/ch01-introduction.md)。开始前核对章节内容和版本，不要把不同版本的正文、代码和图表混用。

- 在单独的中文工作副本中翻译，保留英文原稿。尽量沿用原书目录结构、构建流程和 Typst 模板，确保相对路径仍然有效。
- 翻译标题、正文、列表、表头、表格说明、图注和图片替代文本。保留标题层级、章节顺序、表格结构、强调、脚注、图片路径和锚点。标题翻译后，检查自动生成的锚点是否改变。
- 行内代码、代码块及其语言标记、注释、命令、输出和示例程序一律保留原文。不要改动 `{{#include ../../testkit/src/lib.rs:config}}` 这样的源码引用，也不要把它替换成手抄代码。
- 保留 `[@haskell2010]` 等引用键、文献原题、URL 和链接目标。可以翻译链接文字，例如 `[安装说明](https://brew.sh/)`。独立章节中指向其他章节的链接应指向原书相应页面，不要留下失效的内部跳转。
- 中文使用全角标点；中英文或中文与阿拉伯数字之间留一个半角空格，例如“第 7 章”“用 Rust 编写”。代码里的空格、引号、连字符和标点不变。不要给所有英文术语都加反引号，行内代码样式留给代码元素。
- 单章 PDF 只包含指定章节。保留原书的页面尺寸、标题层级、页眉页脚、页码、图表、代码高亮和书签。优先保证内容完整、字号清晰；不要为强行对齐分页而删减原意。
- 保留作者署名、原作链接和许可信息，标明这是简体中文译本。原书正文采用 CC BY-SA 4.0，代码采用 MIT 许可。

## 5. 交付前检查

- [ ] **只读中文**：能否根据译文和代码复述这一段的推理？每个“它”“这一步”“前者”都指得清楚吗？
- [ ] **检查中英文取舍**：普通叙述中有没有不必要的英文？有没有为了少用英文，反而把熟悉的术语换成了生硬的中文？
- [ ] **对照原文**：段落、例子、否定、条件、时序、语气和技术结论没有遗漏或改变。
- [ ] **核对术语**：保留的英文术语在首次讲解时有清楚的中文说明，后续正文、标题、目录、图表和练习写法一致。容易混淆的概念没有合并。新确定的写法补入本指南。
- [ ] **检查源码差异**：代码块、命令、引用键、源码引入指令、图片路径和链接目标没有意外改动。
- [ ] **检查生成的 PDF**：逐页查看中文字体、行内代码、表格、插图和分页，确认没有缺字、溢出、遮挡或意外空白页。抽查书签、链接和可复制的命令。

## 6. 遇到拿不准的写法，查什么？

- **术语要不要译**：参考 [React 中文文档译文规范](https://github.com/reactjs/zh-hans.react.dev/wiki/React-Translation-Guide)和[术语表](https://github.com/reactjs/zh-hans.react.dev/wiki/The-Glossary-Sheet)区分“通常翻译”和“通常保留英文”的做法。借鉴判断方法，不照搬 React 的术语或代码翻译规则。
- **句子有翻译腔**：参考阮一峰《中文技术文档的写作规范》的[文本篇](https://github.com/ruanyf/document-style-guide/blob/master/docs/text.md)，重点看长句、被动语态、代词和多层修饰语。句子是否拆开，以推理是否清楚为准。
- **Rust 术语怎么写**：查 [Rust 中文社区的术语对照表](https://github.com/rust-lang-cn/english-chinese-glossary-of-rust/blob/master/rust-glossary.md)，再对照本章源码确认含义。不要把 Rust 的 trait 和 Haskell 的 type class 都译成同一个词。

外部资料供参考。技术含义以对应版本的原书、代码和公式为准；本书已经约定的写法以第 2 节为准。遇到原文与实现不符，单独记录疑点，不要悄悄改写原书的结论。
