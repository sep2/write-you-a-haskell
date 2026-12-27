# 《Write You a Haskell》简体中文翻译指南

**用中文带读者写一遍编译器。** 读者不看英文原书，也应该能跟着译文推导类型、读懂代码、解释程序为什么这样运行。等他们翻开论文或去查 Rust 和 Haskell 的文档，又能认出刚才学过的概念。

判断一段译文好不好，先问：“如果我和读者正看着同一段代码，我会怎么讲？”再问：“这样讲，作者会同意吗？”

## 1. 两种写法都有道理时，怎么选

按以下顺序取舍。排在前面的要求不能为了后面的要求让步。

1. **技术准确。** 谁绑定了哪个变量，哪一步先执行，结论在哪些条件下成立，都要经得起代码和推导的检验。
2. **忠实于作者。** 保留作者的问题、论据、例子、判断和语气。即使另有一种讲法也正确，也不要替作者换一套论证。
3. **中文自然。** 让读者顺着中文就能理解，不必在心里还原英文句子。
4. **术语可辨认。** 读者能把书中的概念和源码、论文、诊断信息里的名称对应起来。
5. **全书一致。** 同一概念沿用同一名称。语境变了，先重新判断含义，再决定是否沿用。
6. **原文句式。** 前五项都满足时，才考虑是否保留原句的结构和节奏。

如果原文和实现看起来矛盾，先核对版本、章节和执行引擎。仍有疑问，就在审校记录中写明原句、源码位置和分歧，请另一人复核。**不要悄悄改正原著，也不要把存疑的结论当作已经核实的事实交稿。**

## 2. 以段落为单位翻译

### 动笔前，先读到例子结束

读完这一小节，连同引入的源码、输出以及紧接着的解释一起看。弄清三件事：读者此刻已经知道什么？眼前的例子暴露了什么问题？作者准备在哪一步揭晓答案？

然后暂时移开英文，照着例子用中文讲一遍。可以拆句、合句、调换句内次序，也可以把代词还原成具体名称。保留原有的段落分工，不把代码之后的结论挪到代码之前，更不要提前解答作者留给读者的练习。

最后把两版并排读。先看原文里的每个判断在译文中能否找到，再反过来检查：译文里的每个技术结论，原文都说过吗？

### 示范一：让读者先遇到问题，再认识术语

[第 14 章开头](book/src/ch14-type-classes.md#motivation)用三段话引出字典传递。读第一段时，读者还不知道编译器能帮上什么忙。

**原文**

> How do we compare two lists? We compare their elements, which means we need to know how to compare those elements. We could pass an equality function into every list comparison. That works, but we'd soon spend a lot of our time passing around the same handful of operations.
>
> Type classes let the compiler do that plumbing. We describe the operations in a class and provide implementations in instances. The compiler works out which implementation a call needs and passes it along.
>
> The lovely part is that we don't need a mysterious new runtime feature. A class becomes a record of functions, usually called a _dictionary_. Once we've made those arguments explicit, our existing Core interpreter can run the result. In this chapter we'll follow that translation all the way through.

**译文**

> 怎么判断两个列表是否相等？得逐个比较它们的元素。可我们又怎么知道两个元素是否相等呢？一个办法是，每次比较列表时，都传入一个判断元素是否相等的函数。这样做当然可以，不过很快你就会发现，自己花了不少工夫，传来传去的总是那么几个函数。
>
> 有了 type class，就可以让编译器代劳了。我们在 type class 里声明需要哪些操作，再在各个实例中给出实现。每次调用时，编译器会选出所需的实现，传给被调用的函数。
>
> 妙就妙在，我们根本不用给运行时添什么神秘的新功能。编译器把每个 type class 转换成一条记录，里面存放着一组函数。这样的记录通常叫作*字典*。只要把这些字典作为实参显式传进去，现有的 Core 解释器就能运行转换后的程序。这一章，我们就来看看这个转换从头到尾是怎么做的。

**为什么这样写？** 第一段的 *equality function* 说明这里的 *compare* 是判等，不是比较大小。第二段的 *that plumbing* 指的正是上一段反复传递函数的麻烦。第三段的 *translation* 指编译器做的转换。三个词都得读过上下文才能定下来。若第一句就写“本章介绍基于字典传递的多态实现”，技术上未必错，却把作者精心安排的三个步骤压成了一句摘要。

### 示范二：对着代码讲清先后顺序

[第 18 章](book/src/ch18-anf.md#theory)讨论调用目标未知时，怎样把 `f (g x) (h y)` 拆成几个步骤。先看作者给出的顺序：

```text
let gx = g x
let next = f gx
let hy = h y
let result = next hy
return result
```

**原文**

> Notice where `f gx` sits. If that call fails, we never evaluate `h y`. Naming both arguments first would quietly change our strict language.

**译文**

> 留意 `f gx` 在哪一步执行。要是这次调用失败了，程序就根本不会对 `h y` 求值。如果先把两个实参都算出来，分别给它们取个名字，我们就不知不觉地改变了这门严格求值语言的语义。

这里的 *naming* 不是给变量换个名字。在这段代码里，引入绑定也决定了何时求值。校译时做个小实验：假设第二行失败，第三行还会执行吗？如果读完中文反而觉得要先算出两个实参，译文就错了。

## 3. 什么用中文，什么留英文

不要先给每个单词找译名。先判断读者在这里需要的是**认出一个名称**，还是**理解一个动作**。有时一句话里两者都有。

| 语境 | 本书的写法 | 例子 |
| --- | --- | --- |
| 读者需要照抄、运行或在源码里搜索 | 保留原文和大小写 | 运行 `cargo test --workspace`；查看 `Expr::App` 的定义。 |
| 语言、工具、算法、形式系统或中间语言的名称 | 沿用原名 | 用 Rust 实现 Algorithm W；把 Fun 转换成 Core；用 LLVM 生成本机代码。 |
| 读者会用英文讨论或检索的领域概念 | 保留完整术语，周围用中文 | 为这个 type class 定义实例；检查类型构造器的 kind；做一次 occurs check。 |
| 已有自然、明确的中文说法 | 直接用中文，不逐个附英文 | 编译器、解释器、表达式、闭包、模式匹配、类型推断、类型检查、垃圾回收。 |
| 工程操作和普通叙述 | 讲清读者要做的事 | *Read a chapter together with its diff.* → 读每一章时，不妨对照上一章的代码，看看改了什么。 |

例如，原书第 14 章用 `unwrap :: f a -> a` 说明 *Class parameters may have higher kinds.*

- 过度汉化：类型类的形参可以有高阶种类。
- 英文过多：type class 的 parameter 可以有 higher kind。
- 推荐：type class 的参数也可以有高阶 kind。

### 本书约定保留的名称

- **类型系统与函数式编程**：kind、type class、Monad、occurs check、operator section。写“type class 的参数”，不写“类型 class 的 parameter”。`Monad` 指代码中的声明时保留反引号；泛谈 Monad 定律时用普通字体。
- **求值与控制流**：thunk、continuation、join point、call-by-value、call-by-name、call-by-need。讲策略时保留名称，讲行为时直接说“先求出实参的值”“用到时再求值”“后续使用共享同一个结果”。不要把延迟计算和缓存结果混为一谈。
- **编译器组件与表示**：Renamer、Core、ANF、Flat、Prelude。写“Renamer 为每个绑定分配唯一标识”，但 *rename a variable* 就是“给变量改名”。第 18 章可题作“ANF 与 join point”。
- **缩写与工程名称**：AST、IR、JIT、REPL、GC、ABI、crate。写“精确式 GC”“Rust 工具链”“构建整个工作区”。Rust 的 package 和 crate 不是同一个概念。

第一次**正式讲解**时，借原文的例子说明术语指什么。必要时给出一次对照，如“抽象语法树（AST）”“ANF（A-normal form）”“call-by-push-value（CBPV）”。目录和章节导览不是词典，不必提前展开所有缩写。后文不反复加括号。

### 拿不准时，试写两句

把候选写法分别放回**第一次解释概念的段落**和**后面频繁使用它的段落**。哪一种既能讲明白，又方便读者对照代码？不要只看孤立的词对。

| 英文 | 正在介绍概念时 | 已经知道它指什么时 |
| --- | --- | --- |
| token | 词法分析器把输入拆成一串 token。 | 分析器只需再往前看一个 token。 |
| binder | 在 `\x -> x` 里，第一个 `x` 引入名字，第二个 `x` 引用它。前者就是 binder。 | 从变量出现的位置往外数，最近的 binder 编号为 0。 |
| type scheme | 每次用到 `id` 时，哪些类型变量可以重新选择类型？这就要看 `id` 的 type scheme。 | 每次查找 `id`，都要重新实例化它的 type scheme。 |
| elaboration | 在 elaboration 这一步，编译器把源码中省略的类型实参显式写进 Core。 | 看看编译器给这次调用补上了哪些类型实参。 |
| shadow stack | 除了机器栈，我们还维护一个影子栈（shadow stack），专门记录根所在的内存区间。 | 回收器沿着影子栈找到这些根。 |

表里是示范，不是规定。比如，同样写 shadow stack，若这一章始终对照英文论文讲解，也可以从头到尾保留英文。确定新术语时，记下**概念、采用的写法、首次讲解的位置、例句和例外**，供后续章节复用。要更改约定，回查前文、目录和图表；不要批量替换代码或同形异义词。例如 *the kind of `Maybe`* 是“`Maybe` 的 kind”，*this kind of error* 只是“这类错误”。

## 4. 可以改写到什么程度

**可以换表达，不能替作者多走一步。** 调整语序、补明指代、把名词串拆成动作，都可以。新增推论、假设、比喻、代码或背景知识，不能混入正文。确有必要补充时，先列为审校问题，经确认后另标“译注”。

### 有些小词决定整句话是否成立

| 原文 | 推荐译法 | 不能改成 |
| --- | --- | --- |
| [第 1 章](book/src/ch01-introduction.md)：Forcing an ordinary thunk twice **can** run its computation twice. | 对同一个普通 thunk 强制求值两次，里面的计算**可能**执行两次。 | 每次强制求值都会重新计算。 |
| [第 6 章](book/src/ch06-hindley-milner.md)：A variable can be solved by a type **only if** it does not occur inside that type. | 要用某个类型作为类型变量的解，**前提是**这个类型里没有该变量。 | 只要该变量没有出现，合一就一定成功。 |
| [第 18 章](book/src/ch18-anf.md)：Both forms must preserve stdout, the **first** stderr line, and process status. | 改写前后，标准输出、标准错误输出的**第一行**和进程退出状态都必须保持不变。 | 优化前后，所有输出都必须完全相同。 |

校对这类句子时，问一个具体的问题：原文允许、译文却排除了哪种情况？例如，标准错误输出的第二行发生变化，并不违反上面列出的三项要求。

### 留住作者的声音

作者谈个人选择时用“我”，带读者动手时用“我们”，邀请读者试验时用“你”。不要把个人偏好写成行业共识，也不要把作者的玩笑改成公文或网络俚语。

[第 10 章](book/src/ch10-typed-core.md#motivation)开头写道：

> The type checker has accepted our program. Excellent. Now the compiler gets to rewrite it, which gives us plenty of opportunities to introduce mistakes of our own.

可以写成：

> 程序通过了类型检查。好！接下来轮到编译器改写程序了。这下，我们自己犯错的机会可就多了。

作者在拿写编译器的“我们”开玩笑。译成“后续编译阶段存在引入错误的风险”，事实还在，讲这堂课的人却不见了。

## 5. 在仓库里怎么做

### 开始一章之前

以[原书仓库](https://github.com/sdiehl/write-you-a-haskell)中选定的提交为底稿，记录提交号，在独立的翻译分支或工作副本中工作。对照同一版本的英文 PDF。按 [SUMMARY.md](book/src/SUMMARY.md) 找到本章，读本章列出的新增和修改文件。第 7 章起各阶段有独立的编译器版本，不要拿最终版的行为解释早期示例。

### 改源文件，不改生成物

- **翻译读者要读的内容。** 包括标题、正文、列表、提示、练习、表头、图注、图中说明、替代文本和延伸阅读的介绍。保持标题层级、章节顺序、表格列数与对齐、强调、脚注和引用关系。保留文献原题、作者、引用键、URL、图片路径和链接目标。
- **保留读者要运行或核对的内容。** 行内代码、代码块、语言标记、源码注释、命令、标识符、测试输入、程序输出、报错原文和错误码一律不改。可以翻译诊断表中对 `E0202` 的说明，不能翻译终端实际打印的消息。
- **保留引入指令。** `{{#include ../../testkit/src/lib.rs:config}}` 和 `#![function!(…)]` 等指令由构建工具展开。不要改路径、锚点和符号名，也不要用复制出来的代码替换指令。
- **保留形式记号。** 公式、推导规则、文法和类型签名中的符号、上下标、量词、前提和结论要逐项核对。可以翻译公式里的自然语言说明，但不能把关键字或正文引用的规则名当作说明翻译。
- **按中文排版。** 中文用全角标点。中文与英文、数字或行内代码之间通常留一个半角空格，标点旁不额外加空格。写“第 7 章用 Rust 实现 Fun。”不要给普通英文术语加反引号，也不要为排版改动代码内部的字符。

### 注意构建工具也会读取正文

本仓库有几处把英文文字当作构建标记。制作中文版时要处理这些依赖，不能只看 Markdown 预览：

- [章节收集器](xtask/src/pdf.rs)识别 `Summary`；[章节过滤器](pdf/filters/parts.lua)根据 `Chapter` 和 `Appendix` 生成章号。译完目录和标题，要确认没有多出一页“目录”分部，章号和附录字母也没有丢失。
- [提示框过滤器](pdf/filters/callouts.lua)识别 `Note.`、`Aside.` 和 `Exercise.`；[表格过滤器](pdf/filters/code.lua)用 `No.` 识别章节导览。改成中文后，检查提示框和表格是否仍按原样排版。
- 标题翻译后，自动生成的锚点可能改变。保留原有锚点，检查 [PDF 链接处理](pdf/filters/links.lua)和 HTML 页内跳转，尤其是多章都叫“原理”的小节。
- [附录 E](book/src/appendix-e-diagnostics.md)由[诊断索引脚本](scripts/error-index.py)生成。译文要能通过重新生成得到；不要只改生成结果，也不要为通过检查而删除校验。

## 6. 三轮审校，分别做

初译完成后，每一轮只解决一类问题。最好由不同的人承担。只有一人时，也要分开进行，尤其不要一边盯着英文，一边判断中文是否自然。

### 第一轮：技术审校｜对照原文、代码和公式

- [ ] 原文每项主张都有对应的译文；译文没有多出的结论。否定、量词、必要条件、默认选项和适用范围逐一核过。
- [ ] 能沿本章示例走一遍关键步骤：哪个名字指向哪个绑定？实参何时求值？错误在哪一步发生？改写前后哪些行为必须相同？
- [ ] 例子、反例、诊断信息、练习要求和引用都在。没有把“测试中结果相同”写成“已证明等价”。

### 第二轮：中文审校｜只读译文和随书代码

- [ ] 读完一段，能说明它回答了上文的哪个问题。看到“它”“这里”“这一步”时，不必返回英文猜所指。
- [ ] 读出拗口的句子。把“进行……的处理”换成具体动作，把过长的定语拆开。该重复名称才能消除歧义时，直接重复。
- [ ] 普通英文没有挤进叙述，熟悉的技术名称也没有被生硬地汉化。作者的语气、节奏和幽默仍在。改动了技术表述的句子送回第一轮复核。

### 第三轮：一致性审校｜横向检查全书

- [ ] 对照目录、章节导览、正文、图表、附录和书签，核对术语、章名、阶段名、大小写和缩写。相同概念写法稳定，不同概念没有因统一用词而混淆。
- [ ] 对照英文基线检查源码差异，尤其是反引号内的内容、引入指令、公式、引用键和链接。再比较两版构建后实际展开的代码，避免只核对了指令却引入了不同版本的源码。
- [ ] 每个未解决的问题都能定位到章节、原句和相关代码。影响技术含义的问题未解决前，不标记为审校完成。

## 7. 构建和交付

按[构建说明](BUILDING.md)准备环境。在中文工作副本根目录运行：

```sh
just bootstrap  # 首次安装或工具版本变更时运行
just pdf        # 先构建 HTML，再生成 PDF
```

`just book` 可单独生成 HTML。构建成功只说明工具能处理输入，不代表内容和版面正确。

- [ ] **HTML**：打开 `book/build/html/index.html`，检查目录、上下章、跨章链接、公式、图片、代码高亮和参考文献。确认没有未展开的源码指令或裸露的引用键。
- [ ] **PDF**：逐页检查 `build/write-you-a-haskell.pdf`。保留原版页面尺寸、标题层级、页眉页脚和页码样式。检查中文字体、数学符号、长代码、表格跨页、插图和提示框，排除缺字、遮挡、越界和意外空白页。抽查书签、目录跳转及复制出来的命令。允许重新分页，不能为了对齐英文页码删减内容。
- [ ] **范围**：全书版核对 25 章、附录 A–E 和参考文献。单章版只含指定章节，跨章链接指向可访问的原书页面，不留失效的内部跳转。
- [ ] **署名与许可**：标明简体中文译本、原作者 Stephen Diehl、[英文原书](https://sdiehl.github.io/write-you-a-haskell/)、源码版本和译本改动。正文和原图遵循 [CC BY-SA 4.0](LICENSE-PROSE)，代码遵循 [MIT](LICENSE)，字体保留各自的许可。

## 参考资料

- [React 中文文档译文规范](https://github.com/reactjs/zh-hans.react.dev/wiki/React-Translation-Guide)和[术语表](https://github.com/reactjs/zh-hans.react.dev/wiki/The-Glossary-Sheet)：参考它们如何区分常译、保留和按语境处理的词，不照搬其代码翻译规则。
- [阮一峰《中文技术文档的写作规范》· 文本](https://github.com/ruanyf/document-style-guide/blob/master/docs/text.md)：用来检查长句、代词、被动句和中英文混排。
- [Rust 中文社区术语对照表](https://github.com/rust-lang-cn/english-chinese-glossary-of-rust/blob/master/rust-glossary.md)：核对 Rust 语境下的用法。遇到歧义，回到本章的代码和定义。
