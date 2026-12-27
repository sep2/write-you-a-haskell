# 第 4 章　简单类型 λ 演算 {#chapter-4-simply-typed-lambda-calculus}

> **新增文件**
>
> - `src/types.rs`
>
> **修改的文件**
>
> - `src/ast.rs`
> - `src/eval.rs`
> - `src/lexer.rs`
> - `src/lib.rs`
> - `src/main.rs`
> - `src/names.rs`
> - `src/normal.rs`

## 本章要解决的问题 {#motivation}

哪怕写的是 `1 True`，我们的求值器也会欣然一试。它迟早会发现整数不是函数，可要看出这个错误，我们根本不用运行程序。能不能让编译器帮我们找出来呢？

类型检查器做的正是这类推理。函数类型告诉我们，函数接受什么类型的实参，又返回什么类型的值。检查一次调用时，我们就对照函数类型，看看要传进去的实参类型是否相符。规则很简单，几笔就能写下来，接下来用 Rust 实现时，我们也会紧扣这些规则。

眼下，我们先请程序员给 lambda 的形参标上类型。这样，我们就有了一个明确的起点。到了第 6 章，我们会教编译器自己推断类型，包括那些适用于许多不同种类的值的类型。

## 现在能写些什么 {#the-language-now}

我们能写的类型有 `Int`、`Bool` 和箭头类型。箭头是右结合的，所以 `Int -> Bool -> Int` 就是 `Int -> (Bool -> Int)`。如果箭头左边也是个箭头类型，就得给它加上括号。

```fun
let choose = \(b : Bool) -> \(x : Int) -> \(y : Int) ->
  if b then x else y
in choose True 10 20
```

每个 lambda 形参都要标上类型，不过函数调用、算术运算和作用域的规则都和以前一样。再试试把整数当作函数来调用。这一次，还没轮到求值器出场，类型检查器就报出了 `E0201`。现在，我们能更早发现这个错误了。

## 原理 {#theory}

### 加入类型后的文法 {#the-typed-grammar}

新添的东西就是每个 lambda 形参上的类型标注。先来看看我们能写出哪些类型。函数的输入和输出本身都可以是函数。

$$
\begin{aligned}
\tau & = \text{Int} & \quad & \text{整数} \\
     & \mid \text{Bool} & \quad & \text{布尔值} \\
     & \mid \tau_1 \to \tau_2 & \quad & \text{函数类型}
\end{aligned}
$$

这些表达式的形式我们在上一章就熟悉了。$\lambda x : \tau.\;e$ 中的类型标注告诉检查器，对于 $x$ 的类型，它可以作出什么假设。

$$
\begin{aligned}
e & = x & \quad & \text{变量} \\
  & \mid e_1\;e_2 & \quad & \text{应用} \\
  & \mid \lambda x : \tau.\;e & \quad & \text{带类型标注的抽象} \\
  & \mid n & \quad & \text{整数字面量} \\
  & \mid \text{True}\mid\text{False} & \quad & \text{布尔字面量} \\
  & \mid \text{let}\;x = e_1\;\text{in}\;e_2 & \quad & \text{局部绑定} \\
  & \mid \text{if}\;e_1\;\text{then}\;e_2\;\text{else}\;e_3 & \quad & \text{条件表达式} \\
  & \mid -e & \quad & \text{整数取负} \\
  & \mid e_1\;\mathit{op}\;e_2 & \quad & \text{二元运算}
\end{aligned}
$$

和以前一样，$n$ 是整数，$\mathit{op}$ 是 `+`、`-`、`*`、`/`、`==`、`<` 或 `<=` 之一。这里省略了源码区间和语法分析器在错误恢复时用的占位符。这套文法描述的是我们能解析哪些表达式。至于其中哪些可以安全地运行，就要看下面的类型规则了。比如，`1 True` 在形式上仍然是一次函数应用，但我们无法用类型规则推导出它的类型。

### 类型与安全性 {#typing-and-safety}

先来看看这些记号怎么读，再动手用。在 $\Gamma \vdash e : \tau$ 中，Γ（伽马）代表我们所做的全部假设，$e$ 是表达式，$\tau$ 是它的类型。整个判断读作：“在这些假设下，e 的类型是 τ。”每条规则的横线下方是我们想要得到的结论。要得出这个结论，表达式的各个组成部分得满足哪些条件呢？这些前提就列在横线上方。横线的意思是：“如果上面的前提都成立，下面的结论也就成立。”

类型环境把名字映射到类型。遇到变量时，检查器查找离它最近的同名绑定。检查 lambda 的函数体时，检查器会扩展类型环境。检查函数应用时，则要看实参的类型是否与函数的定义域相符 [@pierce2002]。

$$
\frac{\Gamma, x : \tau \vdash e : \sigma}
{\Gamma \vdash (\mathsf{lambda}\ x : \tau . e) : \tau \to \sigma}
\;\text{(Abs)}
$$

$$
\frac{\Gamma \vdash f : \tau \to \sigma \quad \Gamma \vdash a : \tau}
{\Gamma \vdash f\ a : \sigma}\;\text{(App)}
$$

`if` 的条件必须是 `Bool` 类型，两个分支的类型必须相同。算术运算接受整数，比较运算则返回布尔值。检查 `let` 时，要先检查等号右边的表达式，再扩展环境，所以这种绑定仍然是非递归的。这里没有隐式量化。一个标注为 `Int -> Int` 的恒等函数不能同时还接受 `Bool` 类型的实参。

来看 `\(x : Int) -> x + 1`。我们先在假设中加上一条：`x` 的类型是 `Int`。这样一来，`+` 的两个操作数就都是 `Int` 类型，函数体的类型也就是 `Int`。再用抽象规则，就能从这段推理得出整个函数的类型 `Int -> Int`。把这个函数应用于 `41`，就满足了 App 规则的前提，得到的类型是 `Int`。要是把它应用于 `True`，我们就得设法让 `Bool` 和 `Int` 相等。这条规则用不下去了，而这恰恰就是检查器该停下来的地方。

有两个很有用的概念，能说明我们从类型检查中得到了什么。*保持性*说的是，求值一步不会改变表达式的类型。如果一开始表达式的类型是 `Int`，归约一步后就不该突然冒出个函数来。要证明调用 lambda 时类型保持不变，关键一步是证明：用类型正确的实参代换函数体中的形参，函数体的类型不变。这就是代换引理。

*进展性*说的是，一个类型正确的闭表达式要么已经是值，要么还能再求值一步。求值过程中，我们不会遇到调用 `42` 这样的荒唐事。不过，对于除法原语，这个说法还得加一点限定，因为除以零仍然可能引发运行时错误。在这门语言里，类型检查能帮我们发现表达式各部分之间的类型不匹配，但并不保证每次计算都能成功。Pierce 给出了这些论断的详细证明 [@pierce2002]。

## 实现 {#implementation}

`types.rs` 用递归结构表示箭头类型，打印时会在需要的地方加上括号。我们还没用到元变量或代换映射。

```rust
{{#include ../../crates/ch04_stlc/src/types.rs:types}}
```

文法用右递归来解析箭头右边的类型，也就是函数的陪域。现在，AST 的 lambda 变体除了保存形参名，还保存一个 `Type`，所以只要 lambda 解析成功，就一定带有类型标注。

```text
{{#include ../../crates/ch04_stlc/src/parser.lalrpop:type_grammar}}
```

检查器的实现与类型规则一一对应。类型环境是一个栈，查找时从最内层的绑定开始，逐层向外找。即使检查器在检查作用域内的表达式时遇到错误，也会把这一层的绑定弹出栈。检查函数应用时，先确定函数的类型，再检查实参。这样一来，实参类型不符时，错误信息就能直接指向实参，而不是笼统地指向整个调用。

```rust
{{#include ../../crates/ch04_stlc/src/types.rs:infer}}
```

`expect` 这个小小的辅助函数按结构比较两个简单类型。如果类型不符，它会标出表达式在源码中所占的字节区间，并注明期望的类型和实际得到的类型。相应的源码片段由 Ariadne 排版显示。这个独立的类型检查器一遇到类型错误就会停下来。在此之前，词法分析和作用域检查这两个阶段仍会各自收集遇到的错误。

求值器忽略类型标注，闭包的表示方式也沿用第 3 章的设计。做代换、按正则序归约或转换为 de Bruijn 索引时，处理 lambda 的分支都会保留类型标注。这样，保持性测试就能检查每一步得到的中间项；即使输出时用索引代替了绑定变量的名字，类型标注不同的项也仍然能区分开来。

## 运行示例 {#running-it}

```text
$ cd crates/ch04_stlc
$ cargo run -q -- run tests/programs/typed-return.fun
42
$ cargo run -q -- dump --pass=types tests/programs/church.fun
Int
$ cargo run -q -- repl
STLC: :quit, :type EXPR, :parse EXPR, :trace EXPR.
stlc> :type \(f : Int -> Bool) -> \(x : Int) -> f x
(Int -> Bool) -> Int -> Bool
stlc> :quit
```

`check` 只检查，不求值。两种执行引擎都会先检查类型。`:trace` 也会在显示归约步骤之前拒绝类型不正确的输入。`1 / 0` 能通过类型检查，正是我们预期的结果。尽管执行时会出错，它的类型确实是 `Int`。

## 练习 {#exercises}

1. **入门** 用抽象规则推导 `choose` 示例的类型。
2. **入门** 解释为什么 `(Int -> Bool) -> Int` 中的括号不能省。
3. **进阶** 写一个函数应用表达式，其中函数本身类型正确，实参的类型却不对。看看诊断信息标出了哪一段源码。
4. **挑战** 写出这套演算的代换引理，说明用来替换变量的项必须满足什么条件，再把遇到 lambda 时的证明过程写出来。

## 延伸阅读 {#further-reading}

- **Types and Programming Languages** [@pierce2002]，第 9 章。这一章完整证明了简单类型 λ 演算的进展性和保持性。两者合起来说明，类型正确的程序不会在求值过程中卡住。
- **Principal Type-Schemes for Functional Programs** [@damas1982]。这篇论文给出了主 type scheme 的形式化表述，建立了相应的理论。有了主 type scheme，同一个定义就能用在许多不同的类型上。我们将在第 6 章实现这一机制。
- **[Type Introduction Illustrated for Casual Haskellers](https://takenobu-hs.github.io/downloads/type_introduction_illustrated.pdf)**（[源文件](https://github.com/takenobu-hs/type-introduction-illustrated)）。这份指南用图解介绍 Haskell 类型的背景知识，从简单类型一直讲到 GHC 增添的各种扩展。
