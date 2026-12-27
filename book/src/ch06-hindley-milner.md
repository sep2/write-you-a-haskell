# 第 6 章　Hindley–Milner 类型推断 {#chapter-6-hindleymilner-inference}

> **新增文件**
>
> - `src/algorithm_w.rs`
> - `src/union_find.rs`
>
> **修改的文件**
>
> - `src/types.rs`
> - `src/ast.rs`
> - `src/cbn.rs`
> - `src/cek.rs`
> - `src/eval.rs`
> - `src/lexer.rs`
> - `src/lib.rs`
> - `src/main.rs`
> - `src/names.rs`
> - `src/normal.rs`

## 本章要解决的问题 {#motivation}

看看 `\x -> x`。我们还没说 `x` 是什么类型，却已经知道了一件很有用的事：传进去的是什么，原样返回的就是什么。这个函数的类型一定形如 `a -> a`。

这可真妙！函数一次也没运行，我们就知道了一件对所有可能的调用都成立的事。传入整数、布尔值，甚至另一个函数都行。有了 *type scheme*，每次使用这个函数时都可以自行选择 `a`。Hindley–Milner 类型推断能找出程序所允许的最一般的 type scheme [@damas1982]。

我们会用两种方式来实现 Hindley–Milner 类型推断。Algorithm W 显式记录推断过程中得到的类型代换 [@damas1982]。第二种实现则更新可变的存储单元，用层级来跟踪哪些变量可以泛化。两种实现求解的是同一组方程，只是实现方式各有取舍。我们先把两种实现都写一遍，弄懂算法，再决定把哪一版用到 Fun 里。

## 现在能写些什么 {#the-language-now}

Poly 支持不带类型标注的 lambda 表达式、函数应用、多态 `let`、只能绑定函数的 `let rec`，以及整数、布尔值、条件表达式和算术运算。求值那一章引入的显式 `fix` 形式也保留了下来，方便做对比练习。

```fun
let id = \x -> x in
let first = id 1 in
id True
```

每次用到 `id`，都会独立地实例化它的 type scheme。lambda 形参却不同。`\f -> let first = f 1 in f True` 通不过类型检查，因为在整个 lambda 函数体里，`f` 只能有一个类型。

上一章给形参加的类型标注，现在可以去掉了。尤其是恒等函数，再也不必在接受整数和接受布尔值之间二选一了。我们沿用已经熟悉的求值机制，专心看看编译器是怎么推断出实参的类型可以自由选择的。

## 原理 {#theory}

### 怎么读类型规则 {#how-to-read-a-typing-rule}

头一回看到满满一页类型规则，你也许会觉得有点吓人。其实，用这些记号主要是为了省去翻来覆去说同样几句话的麻烦。每条规则解释一种语法形式。先看横线下面，弄清楚我们想推出什么，再看横线上面，看看需要知道各个组成部分的哪些信息。Pierce 在讲解类型系统时通篇都采用了这种写法 [@pierce2002]。

$$
\Gamma \vdash e : \tau
$$

这条式子读作：“在 Γ 给出的假设下，表达式 e 的类型是 τ。”有些话要反复说，用符号写出来就简短多了：

| 记号 | 含义 |
| ------------------------------------- | -------------------------------------------------------------------- |
| $e$ | 程序中的表达式，例如 `x`、`42` 或 `f x`。 |
| $\tau$, $\alpha$, $\beta$ | 类型，或代表某个类型的类型变量。 |
| $\sigma$ | type scheme，其中的类型变量可以由量词绑定。 |
| $\Gamma$ | 类型环境，记录名字及其已知的类型或 type scheme。 |
| $\Gamma, x : \tau$ | 在环境中加入一条关于 `x` 的局部假设。 |
| $\vdash$ | “在这些假设下，我们可以推出……” |
| $\alpha \to \beta$ | 函数类型。函数接受一个类型为 $\alpha$ 的实参，返回一个类型为 $\beta$ 的值。 |
| $\forall \alpha.\; \alpha \to \alpha$ | 使用这个 type scheme 时，可以自行选择用什么类型替换 $\alpha$。 |

冒号断言表达式具有某个类型，并不对表达式求值。Γ 里存放的是静态假设，不是运行时的值。本章中，Γ 把 let 绑定的名字映射到 type scheme，把 lambda 形参映射到单型。单型用不带量词的 type scheme 表示。规则里用希腊字母写成的变量是数学上的占位符。至于类型推断器用的可变元变量，那是实现上的手段，用来找出哪些类型满足这些规则。

横线表示“如果上面的条件都成立，那么下面的结论就成立”，可不是除号。横线上面空着，说明这条规则没有前提。整数字面量的类型是 `Int`，不必查看任何子表达式就能知道。

$$
\frac{}{\Gamma \vdash 42 : \mathsf{Int}}\;\text{(Int)}
$$

函数应用规则有两个前提，其中有一处类型必须相同：函数的输入类型必须与实参的类型一致。

$$
\frac{\Gamma \vdash e_1 : \alpha \to \beta \quad
\Gamma \vdash e_2 : \alpha}
{\Gamma \vdash e_1\ e_2 : \beta}\;\text{(App)}
$$

如果 `e1` 接受整数、返回布尔值，那么 `e2` 就必须是整数，调用的结果则是布尔值。两处写的都是 $\alpha$，表示这两个位置的类型必须一致。推断时，我们通过合一找出这个共同的类型。规则描述的是怎样的类型关系才成立，并没有规定求解各个前提的顺序。

### 试着做个小推导 {#build-a-small-derivation}

来看 `\x -> x + 1`。先给 `x` 一个暂定的类型。加法规则要求两个操作数都是整数，于是就能确定这个暂定的类型是 `Int`。记 $\Delta = \Gamma, x : \mathsf{Int}$，推导树就能写得紧凑些：

$$
\frac{
  \frac{x : \mathsf{Int} \in \Delta}{\Delta \vdash x : \mathsf{Int}}\;\text{(Var)}
  \quad
  \frac{}{\Delta \vdash 1 : \mathsf{Int}}\;\text{(Int)}
}{\Delta \vdash x + 1 : \mathsf{Int}}\;\text{(Add)}
$$

要得到 Add 所需的两个前提，我们分别看推导树的两片叶子：一边查找环境，另一边应用整数字面量规则。接下来，lambda 规则把关于形参的假设移到函数类型里：

$$
\frac{\Gamma, x : \alpha \vdash e : \beta}
{\Gamma \vdash \lambda x.\;e : \alpha \to \beta}\;\text{(Lam)}
$$

这里的 $\lambda x.\;e$ 就是 `\x -> e`。由 Lam 可得，函数的类型是 `Int -> Int`，而函数体里关于 `x` 的局部假设也从环境中去掉了。要是把 `1` 换成 `True`，Add 就有一个前提不成立，推导也就做不下去了。

### 从单型到 type scheme {#from-monotypes-to-schemes}

`let id = \x -> x in ...` 有意思的地方在于，每次用到 `id`，都可以自行选择实参的类型。我们把这份选择权记在 *type scheme* 里。单型描述的是一个类型，其中可能还有尚未求解的变量。type scheme 则标明，调用者可以为哪些变量重新选择类型。为这些变量创建全新的副本，叫作*实例化*。决定哪些变量可以放心地交给调用者选择，叫作*泛化* [@damas1982]。

如果外围作用域仍然依赖某个变量，我们就不能把它泛化。否则，局部函数表面上可以接受任意类型，暗地里却可能用着外围作用域里一个类型早已固定的值。因此，我们一开始就给 lambda 形参一个单型，所有用到这个形参的地方都共享这个单型。

$$
\frac{\Gamma \vdash e_1 : \tau \quad
\sigma = \mathsf{gen}(\Gamma, \tau) \quad
\Gamma, x : \sigma \vdash e_2 : \beta}
{\Gamma \vdash \mathsf{let}\ x = e_1\ \mathsf{in}\ e_2 : \beta}
\;\text{(Let)}
$$

Let 分三步来读。先推断绑定右侧表达式的类型，再把这个类型泛化。最后，把名字和得到的 type scheme 加入环境，检查主体表达式。关于 $\sigma$ 的等式是个附加条件，用来定义这个 type scheme，并不是另一个要拿来求值的程序。在类型或环境中，如果一个类型变量没有被 type scheme 的量词绑定，它就是*自由*变量。只有当一个类型变量不在环境中自由出现时，我们才能把它泛化。

在 `let id = \x -> x in ...` 中，绑定右侧表达式的类型是 $\alpha \to \alpha$。如果 $\alpha$ 独立于外围环境，我们就把 `id` 绑定到 $\forall \alpha.\;\alpha \to \alpha$。每次在环境中查找这个名字，都会重新实例化这个 type scheme。`id 1` 选的是 `Int`，`id True` 选的是 `Bool`。相比之下，Lam 给 `\f -> ...` 中的形参 `f` 分配的是一个单型。每次用到这个形参，都必须符合同一个类型。量化是 let 规则的事，不能因为一个名字恰好指代函数，就给它的类型加上量词。

合一用来求解类型之间的相等约束。要合一两个箭头类型，先合一它们的定义域，把这一步得到的代换应用到两个陪域上，再合一这两个陪域。要用某个类型作为类型变量的解，前提是这个类型里没有该变量。要是没有这一步 occurs check，函数应用于自身就会要求一个无限类型。occurs check 失败时，报错 `E0202`。基本类型不相容时，报错 `E0201`。

检查递归函数的函数体时，函数只有一个暂定的单型。检查完毕，外围的 `let` 才可以把它泛化。把递归函数转换成 `fix` 形式时，我们用一个普通的单态形参来指代函数自身，这就表达了上述规则。这里没有多态递归。文献 [@kiselyov2013; @remy1992] 详细阐述了基于环境的泛化规则，以及如何利用层级更高效地实现这条规则。

Poly 没有可变状态，所以 `let` 绑定右侧的表达式即使在语法上不是值，它的类型也可以泛化。例如，把一个恒等函数应用到另一个恒等函数上，得到的绑定仍然是多态的。这条不加限制的规则也适用于 Fun。

### 一点小收获 {#a-small-payoff}

短短一个定义能告诉我们多少东西？函数复合就是个绝妙的例子。

```fun
let compose = \f -> \g -> \x -> f (g x) in
compose (\x -> x + 1) (\x -> x * 2) 20
```

结果是 `41`。更有意思的是，`compose` 本身对整数一无所知。它的主类型是 `(b -> c) -> (a -> b) -> a -> c`。`g` 的输出就是 `f` 的输入，所以这两个位置共用一个 `b`。没有什么要求 `a`、`b` 和 `c` 必须是同一个类型。光凭定义里的两次函数应用，我们就能知道这一切。正是这样的例子，让人觉得值得动手写一个类型推断器。

## 实现 {#implementation}

两种算法都用同一套不可变的数据结构来表示输出的类型和 type scheme，但各有自己的合一器和遍历表达式做类型推断的代码。直到推断结束，我们才按变量首次出现的顺序为它们统一编号。这样，比较两种算法得出的主类型时，就可以忽略变量命名上的差别。

```rust
{{#include ../../crates/ch06_poly/src/types.rs:types}}
```

### Algorithm W {#algorithm-w}

`algorithm_w.rs` 把代换、实例化、泛化和推断分开实现。我们把核心规则扩展到 Poly 的算术运算、条件表达式和不动点形式，并保留源码区间，以便报告诊断信息。

代换把变量映射到类型。复合两个代换，就是先应用较早得到的代换，再用较新的代换改写结果。给 type scheme 应用代换时，必须保护好其中由量词绑定的变量，不让它们被替换。

```rust
{{#include ../../crates/ch06_poly/src/algorithm_w.rs:substitution}}
```

处理函数应用时，我们先推断函数的类型，用得到的代换更新环境，再在新环境中推断实参的类型。接着，新建一个类型变量表示结果类型。以实参类型为定义域、结果类型为陪域构造一个箭头类型，再把它与函数的类型合一。

```rust
{{#include ../../crates/ch06_poly/src/algorithm_w.rs:application}}
```

处理 `let` 时，要先把推断绑定右侧表达式时得到的代换应用到环境上，再做泛化。如果仍然依据旧环境做泛化，就可能让一个已经受到约束的变量逃逸出去。

```rust
{{#include ../../crates/ch06_poly/src/algorithm_w.rs:let}}
```

### 用可变存储单元记录解和层级 {#mutable-solutions-and-levels}

`union_find.rs` 不再用显式的代换表，而是给每个元变量分配一个存储单元。单元里记着元变量创建时的层级，有了解就把解也记下来。查找一个已求解的变量所代表的类型时，我们会沿途压缩路径。往后再访问这个变量，就能更快地找到对应的类型。

```rust
{{#include ../../crates/ch06_poly/src/union_find.rs:store}}
```

推断 `let` 绑定右侧表达式的类型时，我们进入更深一层。给一个较早创建的元变量写入解之前，我们会遍历这个解，做 occurs check。同时，我们还会检查从这个解出发能找到的每个元变量。凡是层级比先前那个元变量更深的，都降到与它相同的层级。即使这些变量是在 `let` 内部分配的，现在也都归外围作用域了。

```rust
{{#include ../../crates/ch06_poly/src/union_find.rs:levels}}
```

回到外围层级后，泛化时只选取那些仍处在更深层级、尚未求解的变量，不必扫描环境。每次用到一个 type scheme，都会用新的存储单元替换其中由量词绑定的变量。没有被量化的变量仍是原来的变量，原有的约束也就保留了下来。

```rust
{{#include ../../crates/ch06_poly/src/union_find.rs:let}}
```

试试 `\x -> let y = \z -> x z in ...`。`y` 的类型依赖于 `x`，所以两次调用时，不能各自独立地为它选择类型。要是一次用整数调用 `y`，另一次用布尔值调用它，类型检查就应该失败。读降低层级的代码时，不妨把这个例子放在手边。它恰好能让我们看清楚，泛化过头会出什么问题。我们用这样的例子来比较两个类型推断器的结果，其中也包括本该被拒绝的程序。

## 运行示例 {#running-it}

```text
$ cd crates/ch06_poly
$ cargo run -q -- run tests/programs/poly-id.fun
True
$ cargo run -q -- dump --pass=types tests/programs/missing-annotation.fun
a -> a
$ cargo run -q -- dump --pass=types-w tests/programs/missing-annotation.fun
a -> a
$ cargo run -q -- repl
Poly: :quit, :type EXPR, :parse EXPR, :trace EXPR.
poly> :type \f -> \x -> f x
(a -> b) -> a -> b
poly> :quit
```

`types` 和常规的类型检查流程都使用基于层级的推断器。选用 `types-w`，看到的则是 Algorithm W 独立推断出的结果。显示主类型时，自由变量前的全称量词都省略了。求值时默认使用的仍是严格求值的 CEK 机。换一种类型推断算法，不会改变 CEK 机在运行时算出的值。

## 练习 {#exercises}

1. **入门** 先写下新引入的类型变量，再推断 `\x -> \y -> x` 的类型。
2. **进阶** 逐步追踪推断 `let id = \x -> x in id id` 的类型时得到的代换。
3. **进阶** 解释为什么 `\f -> let a = f 1 in f True` 通不过类型检查，而开头的 `id` 示例却能通过。
4. **挑战** 设有一个内层函数，捕获了外层 lambda 的一个形参。画出相应的元变量存储单元和层级，指出是哪一次合一降低了层级。

## 延伸阅读 {#further-reading}

- **Principal Type-Schemes for Functional Programs** [@damas1982]。这篇论文提出了主 type scheme 的形式化表述，建立了相应的理论，从而保证 Algorithm W 能推断出程序所能具有的最一般的类型。
- **Extension of ML Type System with a Sorted Equational Theory on Types** [@remy1992]。这份报告提出了我们第二种实现所依据的泛化方法，让判断哪些变量可以泛化变得更简单、更高效。
- **How OCaml Type Checker Works** [@kiselyov2013]。这篇文章讲解了我们采用的层级算法。它不必扫描类型环境，就能找出可以泛化的变量。
- **Types and Programming Languages** [@pierce2002]，第 22 章。这一章从约束、合一和 `let` 多态入手，介绍类型重建的基础知识。
- **[Typechecker Zoo](https://sdiehl.github.io/typechecker-zoo/)**。想进一步了解怎样用 Rust 编写类型检查器，可以读读这本书，内容从 Algorithm W 一直讲到依赖类型。
