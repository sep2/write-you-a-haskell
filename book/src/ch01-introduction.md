# 第 1 章　引言 {#chapter-1-introduction}

## 写作缘起 {#motivation}

2014 年，我开始写这本书，原因很简单：我一直找不到自己需要的那本入门书。我找来不少讲函数式语言编译器的资料，有的内容艰深，让人无从入手；有的面向学术界，读者并不是在业界开发软件的人。我希望有人能带着我读懂一个真正能用的编译器，每遇到一个新概念，就讲讲它是怎么回事。

我一点点补上了自己欠缺的知识，可别人何必也花这么长时间呢？想看到什么改变，就从自己做起。抱着这个念头，我决定亲手写出那本一直在找的入门书。我写这本书，就是想给后来的人放下一架梯子。

我们要动手实现 Fun，一门采用严格求值、支持类型推断的函数式语言。它有代数数据类型、名义记录类型和 type class。写 Fun 本身也是件乐事！我们会用 Rust 实现这门语言，最后用 LLVM 生成本机代码。中途我们还会写几个解释器。这样，没等写出代码生成器，我们就能运行程序，每做一步转换也都能检查一下结果。Fun 的语法和类型规则以 Haskell 语言报告为起点 [@haskell2010]。

如果每一步转换的输入和输出都是一门小语言，编译器就容易理解多了。前几章里，我们分别研究语法分析、求值和类型推断。从第 7 章起，每个 crate 都保存着同一个编译器在相应阶段的完整版本。读每一章时，不妨对照上一章的代码，看看改了什么。想回头看看更简单的实现，随时可以运行早先的版本。

## 配置工具 {#tool-setup}

请在搭载 Apple 芯片的 Mac 上使用 macOS，或在 x86-64、AArch64 平台上使用 Linux。构建各章的代码需要 Rust 和 Cargo，运行仓库里预先写好的命令需要 `just`，构建运行时需要 C 编译器和 Boehm GC，编译成本机代码和使用 JIT 则需要 LLVM 22。制作本书另有一套工具链，用 `just bootstrap` 安装。

### macOS {#macos}

安装 Apple 的命令行开发工具。如果还没有 `brew`，请按照 [Homebrew 安装说明](https://brew.sh/)安装。然后安装所需的系统软件包：

```sh
xcode-select --install
brew install git python just llvm@22 bdw-gc pkg-config
export LLVM_SYS_221_PREFIX="$(brew --prefix llvm@22)"
export GC_LIB_DIR="$(brew --prefix bdw-gc)/lib"
```

等命令行工具安装完毕再开始构建。如果希望以后打开终端时也能用到这两个环境变量，就把上面两条设置环境变量的命令写进 shell 配置文件。这里特意指定了 `llvm@22`。如果安装 LLVM 软件包时不指定版本，选到的 ABI 可能与我们的 Rust 绑定所用的 ABI 不同。

### Ubuntu {#ubuntu}

下面的命令适用于 Ubuntu 26.04 LTS，这是撰写本版时最新的长期支持版。这些命令也适用于我们支持的 Ubuntu 24.04 CI 环境。先安装通用工具，再用 [LLVM 官方软件包安装程序](https://apt.llvm.org/)明确指定安装第 22 版：

```sh
sudo apt update
sudo apt install -y build-essential git curl wget ca-certificates \
  gnupg lsb-release software-properties-common python3 pkg-config \
  libgc-dev libssl-dev just
curl -fsSLo /tmp/wyah-llvm.sh https://apt.llvm.org/llvm.sh
sudo bash /tmp/wyah-llvm.sh 22
sudo apt install -y llvm-22-dev libpolly-22-dev
export LLVM_SYS_221_PREFIX=/usr/lib/llvm-22
```

为了方便日后构建，请把上面设置 LLVM 安装路径前缀的那条命令写进 shell 配置文件。发行版默认提供的 Rust 软件包不一定与本书指定的编译器版本一致，所以下一步我们用 rustup 安装 Rust。

### Rust 与源码仓库 {#rust-and-the-repository}

请参照 [Rust 官方安装指南](https://rust-lang.org/tools/install/)。用下面这些命令就能安装 Rust、克隆仓库并进入仓库目录：

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
. "$HOME/.cargo/env"
git clone https://github.com/sdiehl/write-you-a-haskell.git
cd write-you-a-haskell
rustup show
rustc --version
cargo --version
```

在这份工作副本中，`rust-toolchain.toml` 指定使用 Rust 1.99.0，并配上 Clippy 和 rustfmt。需要时，rustup 会自动安装指定的工具链。[rustup 手册](https://rust-lang.github.io/rustup/overrides.html#the-toolchain-file)介绍了按目录指定工具链的工作原理。`just` 是用来运行命令的，并不是又一套构建系统。除了上面介绍的系统软件包，它的[安装指南](https://just.systems/man/en/packages.html)还列出了其他安装方式。

现在，先构建一个代码量不大的章节示例，再构建整个工作区：

```sh
cargo run -p ch02_calc -- repl
just build
cargo fmt --all -- --check
cargo clippy --workspace --all-targets -- -D warnings
```

要生成 HTML 和 PDF，请在本地安装本书指定版本的工具：

```sh
just bootstrap
just book
just pdf
```

初始化时，mdBook 及其预处理器、Pandoc 和 Typst 都会安装到 `.tools` 下。`just` 运行仓库里预先写好的命令时，会把 `.tools/bin` 加到 `PATH` 里。字体已经随仓库提供。打开 `book/build/html/index.html` 或 `build/write-you-a-haskell.pdf` 就可以阅读了。已发布的 HTML 版在 <https://sdiehl.github.io/write-you-a-haskell/>，PDF 版也在同一目录下：<https://sdiehl.github.io/write-you-a-haskell/write-you-a-haskell.pdf>。仓库在 GitHub 上的最新发布版也附有这份 PDF。运行 `cargo test --workspace` 即可执行编译器的全部测试，其中包括针对深度递归和内存分配的回归测试。

### 也可以用 Nix {#nix-alternative}

[安装 Nix](https://nixos.org/download/) 后，就可以用仓库中的 flake 配置开发环境了。无论是在搭载 Apple 芯片的 Mac 上使用 macOS，还是在上述两种架构上使用 Linux，flake 都能提供指定版本的 Rust 工具链、LLVM 22、Boehm GC、C 编译器和开发工具：

```sh
nix --extra-experimental-features 'nix-command flakes' develop
just build
just bootstrap
just pdf
```

锁文件固定了构建软件包所用的输入。Nix 开发环境会设置 LLVM 和 GC 的路径，因此可以省去上面针对各平台安装软件包的步骤。初始化时，仍会把本书指定版本的各项工具安装到 `.tools` 里。

## 为什么选 Rust？ {#why-rust}

2010 年代中期，我刚开始写这本书时，觉得用 Haskell 来讲编译器很合适。它有代数数据类型和模式匹配，语法又简洁，用它写出的转换读起来几乎就像相应的数学定义。可即便在当时，要从这些定义一路写到一个能生成本机代码的完整编译器，也得依赖一些缺少维护的库。以我的经验来看，这些年维护方面的问题越来越严重了。

我依然很喜欢 Haskell 的表层语言。不过，从实用的角度看，我已不再认为它适合用来实现本书的编译器。写编译器，除了要能优雅地变换语法树，还得有持续维护的库绑定、诊断功能、测试工具、打包工具，以及行为可预测的运行时。再加上 Haskell 隐式采用惰性求值，光看我写下的代码，就更难判断程序会怎样分配内存、怎样求值了。编译器要可靠地处理大规模输入，这些代价就不容忽视。

这一版我选了 Rust，因为它的生态系统丰富得多，而且一直有人投入精力开发和改进生产环境所需的工具。我们可以用枚举和模式匹配来表示和处理各种中间语言，用显式的所有权来管理它们占用的存储空间，还能直接使用 LLVM 和本机运行时。有了 Cargo，把各章的编译器版本放在一起构建和测试也很方便。我希望读者能把时间花在学习编译原理和技术上，也希望读者读完最后一章后，还能接着用这套工具链。

就这个项目而言，既要让实现代码富有表现力，又要兼顾工程上的实际需要，Rust 在两者之间取得了最好的平衡。说不定哪天还会有个 OCaml 版。眼下，Haskell 依然是一门值得研究的语言，而要动手写编译器，我想用的是 Rust。

## 为什么不采用惰性求值？ {#why-not-laziness}

我们不必让每一项普通计算都能推迟执行，也能保留 Haskell 最值得我们学习的东西。代数数据类型、模式匹配、主类型、纯粹性和 type class，都值得保留。Fun 把它们和 call-by-value 结合在一起。调用函数之前，先求出实参的值；构造数据之前，先求出构造器各字段的值；对于普通绑定，先对所绑定的表达式求值，再对绑定的主体求值。这样一来，读者就能直接看出计算何时发生、哪里需要存储空间。

在我看来，设计一门新语言时，把隐式惰性求值作为默认策略并不划算。从源码上看，某个绑定似乎早就用完了，挂起的表达式却可能还保留着自己的求值环境。等到强制求值时，实际执行计算的地方可能离引发计算的地方很远，出错的地方也可能离错误的根源很远。共享可以避免重复计算，但也得有一套相应的内存分配和更新机制。严格性分析在许多情况下能让程序重新高效地执行，可我们费这么大工夫才还原出来的成本模型，本来一开始就可以明明白白地写出来。第 5 章会用可以运行的代码来探讨这番取舍。

延迟计算依然有用。要让程序员只在需要时选用延迟计算，我更愿意以 **call-by-push-value**（CBPV）为基础。CBPV 把值与计算分开。计算可以产生一个值，值也可以容纳一个挂起的计算。显式的 thunk 和 force 操作标出了两者的分界。call-by-value 和 call-by-name 都可以用这些更基本的操作来表达 [@levy2001]。这样，程序员或编译器就可以指明哪些地方该推迟计算，而不必处处默认如此。

CBPV 本身并不会记住挂起的计算在求值后得到的结果。要实现 call-by-need，还得让各处共享同一个挂起的计算，并在求值后更新它，记住结果。对同一个普通 thunk 强制求值两次，里面的计算可能执行两次。正是因为能把推迟计算和记住结果区分开来，我才更愿意以 CBPV 为基础来研究惰性求值。Fun 本身仍是一门采用 call-by-value 的严格求值语言，既没有实现 CBPV，也不支持惰性值。至于怎样显式地表达延迟计算，那是以后设计另一门语言时可以探索的方向，超出了本书编译器的范围。

## 章节导览 {#chapter-roadmap}

下面几张表列出了全书的内容。点击章名即可打开相应章节。第 2 至第 6 章各自实现一门独立的语言。第 7 至第 24 章依次给出 Fun 在各个阶段的完整版本。表中每一行写的是你在这一章要动手实现什么，而不是要先学会什么。

### 第一部分：基础 {#part-i-foundations}

| 章号 | 主题 | 你将动手实现的内容 |
| --: | -------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
|   1 | [引言](ch01-introduction.md) | 工作区、测试运行器、各章所用的工具，以及本书 HTML 和 PDF 版的构建流程。 |
|   2 | [语法分析](ch02-parsing.md) | 用 logos 和 LALRPOP 实现的算术语言、供对照的 Pratt 语法分析器、诊断功能和 REPL。 |
|   3 | [λ 演算](ch03-lambda.md) | 代换、de Bruijn 索引、正则序归约和严格求值的闭包。 |
|   4 | [简单类型 λ 演算](ch04-stlc.md) | 带类型标注的函数，以及在求值前运行的类型检查器。 |
|   5 | [求值](ch05-evaluation.md) | 递归函数、只占用常量栈空间的 CEK 机，以及供对照的 call-by-name 实现。 |
|   6 | [Hindley–Milner 类型推断](ch06-hindley-milner.md) | 分别用 Algorithm W 和基于层级的并查集实现多态 let 的类型推断。 |

### 第二部分：前端 {#part-ii-frontend}

| 章号 | 主题 | 你将动手实现的内容 |
| --: | -------------------------------------------------------- | --------------------------------------------------------------------------------------- |
|   7 | [Fun 的设计](ch07-fun.md) | 第一版 Fun 编译器，包括源码区间、诊断功能、编译阶段会话、Core 和命令行界面。 |
|   8 | [布局规则与语法分析器的扩展](ch08-layout.md) | 以缩进划分代码块的布局规则、保留注释的格式化工具、类型签名、运算符的优先级和结合性，以及 operator section。 |
|   9 | [Renamer](ch09-renamer.md) | 唯一名称、词法作用域、按依赖关系分组和相互递归。 |
|  10 | [带类型的 Core 与 Core Lint](ch10-typed-core.md) | 以 System F 为目标的 elaboration，以及用来发现编译器自身错误的独立 Core 一致性检查。 |
|  11 | [数据类型与模式匹配](ch11-datatypes.md) | 代数数据类型、列表与元组、嵌套模式、函数定义等式和守卫。 |
|  12 | [记录](ch12-records.md) | 名义记录类型的构造、更新和模式匹配，以及对点号字段投影的解析。 |
|  13 | [kind 与类型构造器](ch13-kinds.md) | 具有高阶 kind 的类型构造器、kind 推断和类型同义词检查。 |
|  14 | [type class](ch14-type-classes.md) | 约束、实例、超类、默认机制、字典传递和 Double。 |
|  15 | [Monad、do 记法与 IO](ch15-io.md) | 参数具有高阶 kind 的控制流 type class、do 记法、不透明的 IO 和带有副作用的程序。 |
|  16 | [模式匹配的编译](ch16-pattern-compilation.md) | 决策树和 join point，以及模式匹配不穷尽或存在冗余时的警告。 |
|  17 | [Prelude 与自动派生](ch17-prelude.md) | 完整的 Prelude 源码，以及自动生成的 Eq、Ord 和 Show 实例。 |

### 第三部分：后端 {#part-iii-backend}

| 章号 | 主题 | 你将动手实现的内容 |
| --: | ------------------------------------------------------ | -------------------------------------------------------------------------------------- |
|  18 | [ANF 与 join point](ch18-anf.md) | 类型擦除、ANF、小型化简器，以及用迭代方式执行程序的参考解释器。 |
|  19 | [闭包转换](ch19-closures.md) | 显式环境、函数提升、部分应用，以及 Flat IR 的参考解释器。 |
|  20 | [数据表示与运行时](ch20-runtime.md) | 带标签的机器字、堆布局、eval/apply、共用的原语，以及采用 Boehm GC 的运行时。 |
|  21 | [LLVM 代码生成](ch21-llvm.md) | 生成本机目标文件、链接、尾调用，以及与各个解释器比对结果的测试。 |
|  22 | [JIT 与 REPL](ch22-jit.md) | 用 LLVM 执行程序，以及能保留会话状态、查看类型、kind 和各编译阶段结果的 REPL。 |
|  23 | [优化](ch23-optimization.md) | 保留原有计算、找出可达的全局定义，以及用本机数值类型表示中间结果。 |
|  24 | [精确式垃圾回收器（选读）](ch24-garbage-collection.md) | 跟踪活跃的根、维护影子栈（shadow stack），以及实现经过压力测试的复制式垃圾回收器。 |
|  25 | [未来的工作](ch25-future-work.md) | 介绍如何进一步支持惰性求值、模块和更丰富的类型，以及如何扩展优化和调试功能。 |

附录汇集了文法、类型规则、中间表示、运行时 ABI 和诊断信息索引。书末列有参考文献。

## 我们打算怎么写这个编译器 {#how-we-will-build-it}

我们从一个计算器写起。它足够小，我们可以跟着一个表达式，从键入的文本一路看到最后算出的答案。接下来，我们会实现几门小语言，分别探索函数、求值和类型。每门语言都有一份完整的 Rust 实现，你可以运行，也可以动手改。你不必先弄懂整个编译器，就能拿其中一部分做实验。

到了第 7 章，这些想法就在 Fun 里汇合了。从这一章往后，每一章都以上一章的编译器为起点，给它添一样东西。记录扩展了语言本身，type class 让不同类型可以共用一组操作，再往后，我们会教编译器生成本机代码。每一章都有自己的 crate，读到某个版本时，你可以把早先的版本也打开，放在旁边对照着看。

除了读现成的代码，也要看看它是怎么一步步改过来的。每一章都会列出新增和修改过的源文件，重要的排在前面。把两个版本放在一起比较，你就能看出，要支持一项功能，编译器究竟得做些什么。也许得添一种语法节点、一条类型规则，还得把新语法转换成一些更简单的操作。书中的代码直接引自这些源文件，所以你读到的实现就是你运行的那一份。测试也会一章章沿用下来，帮我们检查新添的功能有没有把原本好好的功能弄坏。

等遇到需要理论来解决的问题时，我们再来讲理论。我们会先试一个小例子，看看它引出了什么问题，再引入恰好够用的记号，把答案说准确。你可以先跟着代码和例子走一遍，看过一条规则怎么用，再回头读这条规则。本书不要求你事先学过类型论。要是你熟悉 Rust 的枚举、模式匹配、借用和 Cargo，读起实现来会更轻松些。

## 原理 {#theory}

一个程序要经过编译器好几次改写，计算机才能运行它。难就难在，程序的写法变了，做的事却得保持不变。如果你的程序打印 `42`，我们生成的机器码也应该打印 `42`。如果程序先问你的名字，再向你问好，编译后这两件事也必须按这个顺序发生。

我们会一步一步实现这些转换。先弄清楚源码里的各个部分是怎么组合起来的。比如在 `1 + 2 * 3` 里，乘法表达式是加法的右操作数。接着检查各项操作是否说得通，这样，像把一个数和一个函数相加这样的错误，在程序运行之前就能发现。后面几章会把程序转换成更简单的形式，好让我们更容易生成机器码。

怎么知道一步转换做对了没有？有个实用的办法：给每种形式各写一个小解释器，让它们分别运行同一批例子。如果得出的答案不同，我们就找到了编译器里的一个错误。答案相同并不能证明所有可能的程序都能正确运行，不过这样一来，我们就有了一个切实可行的办法，可以边写边检查。我们还会逐渐学会借助类型和求值规则来推理，研究范围也就不再局限于我们能动手测试的那些例子了 [@pierce2002]。

![我们计划实现的编译流程](img/pipeline.svg)

## 实现 {#implementation}

源码仓库是本书的一部分。每一章都有一个 crate，你可以运行它，拆开来看，再动手改。要是想知道某一步转换究竟做了什么，就让编译器把这一步的输出打印出来，和输入比一比。养成这个习惯，比盯着实现代码等着自己开窍，能学到的东西多得多。

随着编译器的功能越来越多，我们也希望原来的例子还能照常运行。`testkit` 会运行一些小程序，检查它们的输出、错误和退出状态。到了后面的章节，它还会让几个不同的执行引擎运行同一个程序。要是两个引擎给出的结果不一致，我们就有了一个具体的问题可以追查。

```rust
{{#include ../../testkit/src/lib.rs:config}}
```

复制一章的代码、检查从前几章沿用下来的例子，这些重复的工作都交给 `xtask`。书中的 Rust 代码直接引自各章的源文件。你可以在相应的 crate 里找到书中引用的函数，拿正在读的这段代码做实验。HTML 和 PDF 用的是同一套章节源文件。

## 运行与构建 {#running-it}

用 `just bootstrap` 安装本书指定版本的工具，然后运行：

```text
$ cargo test --workspace
$ just book
$ just pdf
```

HTML 版在 `book/build/html/` 目录下，PDF 版是 `build/write-you-a-haskell.pdf`。从第 2 章起，我们会用编译器的 `--dump` 命令查看各编译阶段的输出。第 1 章还没有可供查看输出的编译阶段。

## 延伸阅读 {#further-reading}

- **Haskell 2010 Language Report** [@haskell2010]。这份报告定义了 Haskell 语言。Fun 的语法和类型规则就取自 Haskell，不过 Haskell 采用惰性求值，Fun 采用严格求值。
- **Types and Programming Languages** [@pierce2002]，第 3 章和第 8 章。这两章介绍了操作语义和类型规则的基础知识。本书描述每一门语言时都会用到这套记号。
- **How OCaml Type Checker Works** [@kiselyov2013]。这篇文章介绍了我们在第 6 章实现的类型推断算法的背景。这个算法把类型泛化看作一种依赖关系跟踪。
- **[GHC Reading Guide](https://takenobu-hs.github.io/downloads/haskell_ghc_reading_guide.pdf)**（[源文件](https://github.com/takenobu-hs/haskell-ghc-reading-guide)）。如果你想进一步了解 GHC 本身，不妨读读这份指南。它为你画出了一幅 GHC 源码目录树和编译流程的地图。
