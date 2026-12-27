# 第 10 章　带类型的 Core 与 Core Lint {#chapter-10-typed-core-and-core-lint}

> **新增文件**
>
> - `src/core_lint.rs`
> - `src/core_type.rs`
>
> **修改的文件**
>
> - `src/core.rs`
> - `src/elaborate.rs`
> - `src/typecheck.rs`
> - `src/eval.rs`
> - `src/lib.rs`
> - `src/main.rs`
> - `src/rename.rs`
> - `src/renamed.rs`

## 本章要解决的问题 {#motivation}

程序通过了类型检查。好！接下来轮到编译器改写程序了。这下，我们自己犯错的机会可就多了。我们可能传错实参，漏掉一次类型实例化，或者重复使用某个变量的标识。要是我们把程序转换错了，源程序写得再对也没用。

我们要在 Core 里显式写出类型，再为 Core 写一个检查器。这个检查器的工作比类型推断轻松些。答案都已经写在树里了，它只需核对这些答案是否彼此吻合。这样一来，哪一步转换出了错，我们就能在那一步附近发现问题。编译器能自己检查自己的作业，还真挺有用。

## 现在能写些什么 {#the-language-now}

我们仍然可以写多态函数，使用时也不必写出类型实参。

```fun
id x = x

number = id 42

main = id True
```

在 Core 里，`id` 的定义对一个类型变量做了抽象。源程序中两处用到它的地方，第一处把它应用于 `Int`，第二处则应用于 `Bool`。这两次类型应用在 IR 里都有实实在在的节点，并非无类型表达式上的注释。求值器会忽略这些类型，所以程序打印的仍然是 `True`。

## 原理 {#theory}

源表达式 `id 42` 里藏着一个小小的选择：这次我们用的是恒等函数在 `Int` 上的实例。System F 让我们有办法把这个选择写进程序里。*类型抽象*引入一个类型形参，*类型应用*则为这个形参选定一个类型。Girard 和 Reynolds 提出了这种显式处理多态的办法 [@girard1972; @reynolds1974]。

不妨把这两种新形式和普通的 lambda 表达式、函数调用放在一起看。普通的 lambda 表达式等着接收一个值，类型抽象则等着接收一个类型。虽然类型实参在运行前就会消失，这个类比还是能帮助我们读懂下面的规则。

$$
\frac{\Gamma, \alpha \vdash e : \tau \quad \alpha \notin \mathsf{ftv}(\Gamma)}{\Gamma \vdash \Lambda\alpha.e : \forall\alpha.\tau}\;\text{(Type abstraction)}
$$

$$
\frac{\Gamma \vdash e : \forall\alpha.\tau \quad \Gamma \vdash \sigma : *}{\Gamma \vdash e[\sigma] : \tau[\sigma/\alpha]}\;\text{(Type application)}
$$

本章中，每个类型 binder 引入的类型变量都有相同的 kind，也就是 `*`。以后引入具有高阶 kind 的类型构造器时，我们会扩充 kind 判断规则。普通应用仍然要求函数具有箭头类型。如果函数的类型最外层是全称量词，就得先把类型实参传给它。

Core 支持完整的 System F，而 Fun 提供给程序员的仍然只有 HM 多态。我们用手工构造的 Core 项来检验这一区别，不必扩充源语言的语法 [@pierce2002]。

## 实现 {#implementation}

### Core 的数据类型 {#the-core-datatypes}

先不急着看 Rust 代码，我们可以用一小段文法来描述同一门语言。每条竖线都读作“或”。表达式 $e$ 可以是下面任意一种形式，最右边一列说明了每种形式的用途。

$$
\begin{aligned}
e & = x & \quad & \text{局部变量} \\
  & \mid g & \quad & \text{全局引用} \\
  & \mid \ell & \quad & \text{字面量} \\
  & \mid e_1\;e_2 & \quad & \text{应用} \\
  & \mid \lambda x : \tau.\;e & \quad & \text{项抽象} \\
  & \mid \Lambda\alpha.\;e & \quad & \text{类型抽象} \\
  & \mid e[\tau] & \quad & \text{类型应用} \\
  & \mid \text{let}\;b\;\text{in}\;e & \quad & \text{绑定组} \\
  & \mid \text{if}\;e_1\;\text{then}\;e_2\;\text{else}\;e_3 & \quad & \text{条件表达式} \\
  & \mid p[\overline{\tau}](\overline{e}) & \quad & \text{原语操作}
\end{aligned}
$$

这里，$x$ 和 $g$ 分别是局部值和全局值的名字，$\ell$ 是字面量，$p$ 是原语。上横线表示序列，所以 $\overline{e}$ 表示按求值顺序排列的原语操作数。为了书写简便，这里略去了源码区间，不过用 Rust 表示这些表达式时，我们仍然保留了源码区间，以便报告诊断信息。

类型和绑定组也有各自的文法。

$$
\begin{aligned}
\tau & = \text{Int}\mid\text{Bool}\mid\text{Char}\mid\text{String} & \quad & \text{基本类型} \\
     & \mid \alpha & \quad & \text{类型变量} \\
     & \mid \tau_1 \to \tau_2 & \quad & \text{函数类型} \\
     & \mid \forall\alpha.\;\tau & \quad & \text{全称类型} \\
b & = x : \tau = e & \quad & \text{非递归绑定} \\
  & \mid \text{rec}\;\{\overline{x : \tau = e}\} & \quad & \text{递归绑定组}
\end{aligned}
$$

递归组中每个名字的作用域都涵盖组内所有绑定的右侧表达式。Core Lint 还会检查这些右侧表达式是否定义了函数，函数外面可以包着类型抽象。对于非递归绑定，只有在 `let` 的主体中才能用到新引入的名字。

留意这里两种不同的 lambda。在 $\Lambda\alpha.\;\lambda x : \alpha.\;x$ 中，大写的 $\Lambda$ 并不选取任何值。它引入一个类型形参，供普通的 $\lambda$ 使用。把这个恒等函数先应用于一个类型，再应用于一个值，就得到 $(\Lambda\alpha.\;\lambda x : \alpha.\;x)[\mathsf{Int}]\;42$。这就是开头那个源表达式 `id 42` 的显式写法。

我们用 Rust 的枚举来表示 Core 表达式。每个变量和每个项 binder 都带有一个 `Id`，里面记着各自的类型，因此 Core Lint 无须重新做类型推断就能检查整棵树。

```rust
#![struct!("../../crates/ch10_core/src/core.rs", Id)]
```

表达式的构造器区分了项层面的函数抽象和应用（`Lam`、`App`）与类型层面的抽象和实例化（`TyLam`、`TyApp`）。`Let` 保留了 Renamer 划分出的递归分量。`Prim` 带有显式类型实参、求值后的操作数，以及出错时用来定位的源码区间。

```rust
#![enum!("../../crates/ch10_core/src/core.rs", Expr)]
```

绑定组里存放着带类型的名字和对应的右侧表达式。一个程序由一系列按顺序排列的绑定组和一个入口点组成：

```rust
#![struct!("../../crates/ch10_core/src/core.rs", Bind)]
#![struct!("../../crates/ch10_core/src/core.rs", BindGroup)]
#![struct!("../../crates/ch10_core/src/core.rs", Program)]
```

这一章我们仍然用 `If`。第 11 章会引入数据类型构造器和模式匹配，第 16 章再引入扁平的 case 表达式和 join point。趁着枚举的变体还不多，我们可以先实现 elaboration，生成带类型的 Core，再实现相应的一致性检查。

### 记录类型推断的结果 {#recording-inference-results}

经过 Renamer 处理的表达式现在都有了稳定的节点编号。类型检查器会记下每处变量引用所用的新鲜类型实参、每个绑定的 type scheme，以及每个 lambda 形参的单型。返回前，检查器会遍历所有这些类型，把其中已有解的元变量替换成相应的解（zonk）。这样，elaboration 就完全不必访问存放元变量的可变存储区。

推断递归组中各个绑定的类型时，如果遇到对同组绑定的引用，起初查到的是一个暂定的单型。等整个分量完成泛化，elaboration 就会用相应的泛化变量来实例化 Core 中对该分量的递归引用。普通的变量引用则使用推断时记下的新鲜类型实参。

### 在 elaboration 中显式写出多态 {#elaborating-polymorphism}

每个经过泛化的元变量都会分到一个新的 Core 类型变量标识。构造 binder 的类型时，我们在转换后的单型外面包上 `Forall`。构造绑定的右侧表达式时，则在项外面包上相应的 `TyLam`。外层函数的类型抽象所绑定的类型变量，仍然可以出现在局部绑定的 type scheme 中。

```rust
{{#include ../../crates/ch10_core/src/elaborate.rs:generalize-core}}
```

变量引用外面会加上 `TyApp`，lambda 形参也带上了转换后的类型。Core 区分全局引用和局部变量。Core Lint 会对照环境中的声明核对 binder 的类型标注，所以即使给一处本来就有错的变量引用标上一个看似合理的类型，也骗不过它。

如果一个内部类型变量没有出现在任何外层绑定的 type scheme 中，就需要为它选一个闭类型作见证。`(\f -> 42) (\x -> x)` 就是一个例子。对于这些最终会被擦除的类型标注，我们用 `Int`。这样做并没有给源表达式指定默认类型，也没有消解有歧义的 type class 约束。

### 独立的一致性检查 {#independent-lint}

检查器分别维护项和类型的作用域，还用集合记录已经用过的 binder 标识。它会检查普通应用是否符合箭头类型的要求、原语的实参是否齐备，还会检查条件表达式的分支、递归函数组以及 binder 的类型标注。下面是显式类型抽象和类型应用的检查规则：

```rust
{{#include ../../crates/ch10_core/src/core_lint.rs:type-rules}}
```

类型应用需要在全称量词的主体中做代换。代换时必须避免捕获类型实参中的自由类型变量，即使 Core 项不是由我们的 elaboration 代码生成的，也得如此。实现中一旦遇到冲突，就给相应的 binder 换一个全新的标识：

```rust
{{#include ../../crates/ch10_core/src/core_type.rs:type-substitution}}
```

我们按 α 等价判断两个类型是否相等，所以两个 `forall` 类型即使给绑定的类型变量用了不同的标识，也可能表示同一个类型。相比之下，自由类型变量要想相等，就必须指向外层的同一个 binder。

```rust
{{#include ../../crates/ch10_core/src/core_lint.rs:core-lint}}
```

> **旁注** 如果编译器出了错，在应用多态恒等函数时漏掉了 `TyApp`，就会得到这条报错：`Core application of non-function type forall t0. t0 -> t0`。源程序可能完全合法，生成的 Core 却不合法。针对不合法 Core 的测试会直接检查能否检出这个错误，无须重新对源程序做类型推断。

### 类型擦除与严格求值 {#erasure-and-strict-execution}

`TyLam` 和 `TyApp` 都不会分配运行时对象。解释器遇到这两种节点时会直接往下走，不对运行时的值做代换。这就是类型擦除，并不是为 System F 另设了一套运行时求值策略。

尤其要注意，类型抽象不会推迟对初始化表达式的严格求值。下面这个多态绑定虽然没人用，但还没选定 `main` 作为入口点，它的初始化就会失败：

```fun
unused = (\x -> \y -> y) (div 1 0)

main = 42
```

第 18 章会引入一种 IR，显式表示类型擦除后的程序。而运行测试集中的程序时，我们现在就已经启用了 `--lint`。

## 运行示例 {#running-it}

```text
$ cd crates/ch10_core
$ cargo run -q -- run tests/programs/core/self-instantiation.fun --lint
42
$ cargo run -q -- dump --pass=core --no-prelude tests/programs/layout/signature.fun
nonrec { id#0 : forall t0. t0 -> t0 = (type-lambda t0 (lambda x#2 : t0 x#2)); }
nonrec { main#1 : Int = (app (type-app @id#0 Int) 42); }
$ cargo test -p ch10_core --test system_f
```

有个实验值得一试：从一个小小的 Core 项里删掉一次类型应用，再运行 Core Lint。源语言的类型检查器完全不参与这项测试。我们故意犯一个只有编译器才可能犯的错误，看看第二个检查器能不能发现。它应该在求值前就拒绝这个项。

## 练习 {#exercises}

1. **入门** 在 `id id 42` 的 Core 转储中找出每一处类型抽象和类型应用。
2. **进阶** 局部绑定捕获了一个外层类型变量。为什么这个变量在该绑定的 type scheme 中仍是自由的，在完整的 Core 程序中却有对应的 binder？
3. **进阶** 构造一个不合法的 Core 原语调用，要求实参数量正确，但操作数类型有误。
4. **挑战** 举例说明，如果不再为冲突的 binder 换用新标识，类型代换会怎样误捕获变量。再解释为什么单靠 α 等价无法纠正这个错误。

## 延伸阅读 {#further-reading}

- **Interprétation fonctionnelle et élimination des coupures de l'arithmétique d'ordre supérieur** [@girard1972]。这篇学位论文提出了 System F 的形式化定义，建立了相应的理论。我们的 Core 就以这套演算为基础。在这套演算中，对类型的抽象显式地写在项里。
- **Towards a Theory of Type Structure** [@reynolds1974]。这篇论文从程序设计的角度出发，独立提出了同一套演算，称之为多态 lambda 演算。
- **Types and Programming Languages** [@pierce2002]，第 23 章。这一章介绍了 System F 的背景知识，其中就有 Core Lint 用来检查类型抽象和类型应用的类型规则。
