# 第 18 章　ANF 与 join point {#chapter-18-a-normal-form-and-join-points}

> **新增文件**
>
> - `src/erase.rs`
> - `src/anf.rs`
> - `src/anf_simplify.rs`
> - `src/anf_machine.rs`
> - `src/anf_lint.rs`
>
> **修改的文件**
>
> - `src/lib.rs`
> - `src/main.rs`

## 本章要解决的问题 {#motivation}

来看 `f (g x) (h y)`。要运行这个表达式，我们得按正确的顺序对函数和实参求值，在计算 `h y` 时保留 `g x` 的结果，再完成最后一次调用。到目前为止，这些事都是解释器替我们安排的。可要生成代码，就得让代码生成器看清每一步。

A-normal form 通常简称 ANF。在 ANF 里，我们给这些中间结果一一取名，写成绑定。这样一来，函数调用和其他操作的操作数就都很简单，不再是嵌套的计算。名字听起来颇有气派，其实不过是引入几个用得上的局部变量。

这也正是请回第 5 章那台 CEK 机的好时机。我们要用显式的 continuation 栈来运行 ANF，这回还要支持 Fun 的所有数据、字典、IO 和 join point。这样，我们一边为生成本机代码做准备，一边还可以拿 ANF 的运行结果和 Core 的比一比。

## 现在能写些什么 {#the-language-now}

我们来看一个 case 表达式，看看另一段计算怎样用到它的结果。

```fun
{{#include ../../crates/ch18_anf/tests/programs/anf/case-continuation.fun}}
```

不管哪个分支返回了值，程序都得给这个值加上三，再把结果打印一次。ANF 把这段共用的 continuation 显式写成一个 join point，不必往每个分支里各复制一份。新增的 `--engine=anf` 选项也是默认选项，用的是一台以迭代方式执行程序的抽象机。要用原来的参考解释器，仍可选 `--engine=core`。

用 `--no-simplify` 可以看到尚未经过可选改写的 ANF。改写前后，标准输出、标准错误输出的第一行和进程退出状态都必须保持不变。尤其要记住，采用严格求值时，即使某个绑定从未用到，程序也仍会对它的初始化表达式求值。不能仅仅因为一条除法运算的结果无人使用，就把这条会出错的运算删掉。

## 原理 {#theory}

在 `f (g x) (h y)` 里，真正要做的计算都在那几次调用里。名字本身只是指向值。ANF 把这一区别直接体现在语法里。*原子*是字面量，或是对已有值的引用。绑定的右侧以原子为操作数，执行一次操作，`Let` 则给结果取个名字。原先嵌套在一起的计算，现在有了明确的先后顺序 [@flanagan1993]。

如果不知道 `f` 是哪个函数，`f (g x) (h y)` 的求值顺序大致可以写成下面这样。这里先把柯里化后的每次调用分别写出来，暂不合并那些可以安全合并的调用。

```text
let gx = g x
let next = f gx
let hy = h y
let result = next hy
return result
```

留意 `f gx` 在哪一步执行。要是这次调用失败了，程序就根本不会对 `h y` 求值。如果先把两个实参都算出来，分别给它们取个名字，我们就不知不觉地改变了这门严格求值语言的语义。

有了分支，还得再想个办法。来看 `(if b then 10 else 20) + 3`，不管走哪个分支，最后都得做同一次加法。我们只需给这段剩下的计算取一次名字。

```text
join finish(value) =
  let result = value + 3
  return result
case b of
  True  -> jump finish(10)
  False -> jump finish(20)
```

这里用的是便于讲解的 ANF 记法。我们把选中的值传给 `finish`，不必把它的主体复制到两个分支里。join point 只用于局部控制流，不能像普通函数那样作为结果返回，也不能放进列表里。

转换时，我们会传入一个上下文，说明拿到结果后该做什么。在函数末尾，就返回这个原子。在表达式内部，就把这个原子绑定到一个名字上，接着往下算。在 case 分支末尾，则可以跳到一段共用的 continuation。这种表示把 join point 限定在局部，不让它成为一等值，出发点与 Maurer 等人讨论的 join point 一致 [@maurer2017]。我们并没有把每个函数都改成显式接收 continuation 的函数。

为什么可以擦除类型？看看 System F 中的类型抽象和类型应用起什么作用就明白了。它们用来选择和描述计算，本身却不在运行时做任何计算 [@pierce2002]。字典实参就不同了。字典里有实实在在的方法实现，必须作为普通值保留下来。在擦除类型之前，IO 就已经表示成了接受单元值的函数。

一次调用是不是处在尾位置，要看调用之后还剩什么事要做。如果这次调用的结果直接就是当前函数的返回值，抽象机就不必为当前函数保留返回栈帧。非尾调用则必须记住返回后还有哪些计算要做。因此，宿主语言的栈空间用量恒定，并不意味着每个递归程序的内存用量都恒定。非尾调用留下的待完成计算仍可能让显式的 continuation 栈越长越大。把 CEK 机的 continuation 显式表示出来，实际好处就在这里 [@felleisen1986]。

## 实现 {#implementation}

`erase::erase` 从可执行代码中去掉类型信息，同时保持全局初始化的顺序不变。它借助工作表做后序遍历，去掉 `TyLam` 和 `TyApp`，保留字典项。要是发现上一编译阶段还有嵌套的 `Match` 没处理掉，它就会拒绝这段代码。构造器和源码位置的只读元数据仍保留下来，供原语、打印程序和诊断程序使用。

```rust
#![function!("../../crates/ch18_anf/src/erase.rs", erase)]
```

### ANF 的文法 {#the-anf-grammar}

下面用符号写出这门描述控制流的语言。我们用 $a$ 表示原子，$r$ 表示绑定的右侧，$e$ 表示完整的 ANF 主体。每一行都对应下文 Rust 枚举中的一个变体。

$$
\begin{aligned}
e & = \text{let}\;x = r\;\text{in}\;e & \quad & \text{严格求值的绑定} \\
  & \mid \text{letrec}\;\{\overline{x = \lambda\overline{y}.\;e_1}\}\;\text{in}\;e_2 & \quad & \text{递归函数} \\
  & \mid \text{join}\;j(\overline{x}) = e_1\;\text{in}\;e_2 & \quad & \text{局部 continuation} \\
  & \mid \text{jump}\;j(\overline{a}) & \quad & \text{跳转到 join point} \\
  & \mid \text{case}\;a\;\text{of}\;\{\overline{q\;\overline{x}\to e}\} & \quad & \text{根据原子选择分支} \\
  & \mid \text{return}\;a & \quad & \text{返回一个值} \\
  & \mid \text{tailcall}\;a(\overline{a}) & \quad & \text{替换当前调用} \\
  & \mid \text{fail}_{s} & \quad & \text{匹配失败，源码区间为 }s
\end{aligned}
$$

上划线表示序列。名字 $j$ 标识一个 join point，$q$ 则是分支的构造器标签、字面量或默认分支标记。构造器分支把各个字段分别绑定到 $\overline{x}$。字面量分支和默认分支都没有字段 binder。

再看看这些更小的组成部分，就知道名字里的“范式”是什么意思了。操作数永远是原子，绝不会是另一个尚待执行的调用。

$$
\begin{aligned}
a & = x & \quad & \text{局部变量} \\
  & \mid g & \quad & \text{全局引用} \\
  & \mid \ell & \quad & \text{字面量} \\
r & = a & \quad & \text{原子} \\
  & \mid a(\overline{a}) & \quad & \text{函数调用} \\
  & \mid K(\overline{a}) & \quad & \text{构造器} \\
  & \mid p(\overline{a}) & \quad & \text{原语操作} \\
  & \mid \lambda\overline{x}.\;e & \quad & \text{函数值} \\
  & \mid \text{field}\;a\;i & \quad & \text{字段的索引为 }i
\end{aligned}
$$

这里，$K$ 是构造器的名字，$p$ 是原语的名字。文法中略去了原语的源码区间。与 Core 中的 lambda 不同，这里的 lambda 可以接受多个形参，类型抽象和类型应用也都已经消失了。

现在，从语法上就能看出普通调用和尾调用的区别。$\mathsf{let}\;x = f(a)\;\mathsf{in}\;e$ 保留了调用结束后还要做的计算。$\mathsf{tailcall}\;f(a)$ 则没有这样的后续主体。跳转也没有后续主体，不过它不会离开当前函数，而是把控制权交给局部的 join point。

ANF 的控制流语言把普通绑定、递归闭包、分支、join point 和终结当前计算的控制转移区分开来。`Fail` 保留了模式匹配失败处的源码区间：

```rust
#![enum!("../../crates/ch18_anf/src/anf.rs", Anf)]
```

转换器的上下文只有三种。结果一旦变成原子，`finish` 就按上下文的要求处理它。转换器用一个向量存放尚待完成的转换任务，因此，再长的表达式也不会引起一长串嵌套的 Rust 调用：

```rust
#![enum!("../../crates/ch18_anf/src/anf.rs", Context)]
#![function!("../../crates/ch18_anf/src/anf.rs", Convert::finish)]
```

遇到不在尾位置的 case 表达式，转换器会把后续上下文写成一个 join point，为它引入一个形参，再用跳转上下文转换各个分支。Core 中已有的 join point 会保留下来。相邻的 lambda 会合并成一个有多个形参的 lambda。这样得到的是语法上的元数，不是从函数类型推断出来的元数。

转换函数应用时，必须遵守柯里化调用的先后顺序。在 `f a b` 里，还没轮到对 `b` 求值，调用 `f a` 就可能已经失败了。要是把两个实参合在一起，先全部求值再调用函数，就会改变哪个错误最先出现。转换器把多个实参合并到一次调用中时，实参个数不能超过已知的语法元数。调用目标未知时，每次调用只接收一个实参；遇到过饱和调用，也得在实参数达到已知元数时先做一次调用，再处理剩下的实参。`known-prefix-error` 这项回归测试专门检查了这个顺序。

`anf_simplify` 会传播原子，在构造器已知时选出对应的分支，删去结果无人使用且右侧总能成功求值的绑定。如果一个 lambda 刚定义就被调用，而且实参齐备，简化器还会对它做归约。函数调用、有副作用的操作和可能失败的原语都会保留。β 归约规则还会检查函数是否逃逸。要是把函数当作实参传给它自己，就像前面见过的 `id id` 那样，我们就不能直接删掉它的绑定。独立的 ANF 一致性检查在执行前进行，核对名字、作用域、join point 的元数，以及每个新引入的 binder 是否都有唯一的标识。

抽象机在一个循环里运行，每一步都处于执行代码、应用函数或返回结果这三种状态之一。栈帧记录两类信息：一类是 continuation，说明非尾调用返回后该怎样继续处理绑定；另一类是过饱和调用中剩下的实参：

```rust
#![enum!("../../crates/ch18_anf/src/anf_machine.rs", State)]
#![enum!("../../crates/ch18_anf/src/anf_machine.rs", Frame)]
```

闭包里有一个 lambda 和一份共享的词法环境。每组递归函数只构建一次，放在抽象机自己维护的表里。组内的闭包保存该组在表中的索引，这样既能避免引用计数形成环，也不必每次调用都重新构建闭包。实参不足时，抽象机返回一个部分应用。实参过多时，抽象机把剩下的实参传给这次调用返回的函数。尾调用替换当前状态，跳转则进入 join point 按词法作用域捕获的环境。这两种控制转移都不会递归调用 Rust 写的解释器。抽象机通过一个只传递数据的适配器，把原语所需的值交给现有的原语实现。处理控制流时，抽象机不会调用 Core 求值器。

## 运行示例 {#running-it}

```text
$ cd crates/ch18_anf
$ cargo run -q -- run tests/programs/anf/case-continuation.fun --lint
7
$ cargo run -q -- dump --pass=types tests/programs/anf/case-continuation.fun
main : IO ()
```

用 `--pass=erase` 可以看到擦除类型后的 Core，用 `--pass=anf` 可以看到哪些操作有了名字。再加上 `--no-simplify` 运行一次，就能分清哪些变化来自转换，哪些来自改写。再用 `--engine=core` 执行一次程序，把参考解释器的结果和 ANF 抽象机的结果比一比。转储内容中也包括 Prelude。`tests/anf.rs` 里的小型快照分别展示了各项转换，例如不在尾位置的 case 表达式的转换，以及为处理守卫失败而设置的 join point。

除了手写的例子，我们还用 `testkit/src/gen.rs` 生成一些类型正确的小程序，里面有算术运算、局部绑定、分支、递归和列表。我们另用一套独立的计算方法求出预期结果，整数溢出时按回绕处理。两个执行引擎的结果都必须与预期结果一致。测试一旦失败，我们就保存源码和随机种子。这样，碰到意料之外的结果，手头就有了一个可以调试的程序。

要检验抽象机的控制流，做一次需要调用一百万次函数的求和运算就很合适。除了看程序能不能算完，我们还要测量有多少个 continuation 等着执行。尾调用应该替换当前计算。非尾调用则可能把更多待完成的计算压入分配在堆上的 continuation 栈。两者都不需要在 Rust 调用栈上再添一个栈帧。Core 也有自己的显式抽象机，所以比较 Core 和 ANF 的执行结果，还能检查转换有没有改变答案。

## 练习 {#exercises}

1. **入门** 在未经简化的 ANF 转储中，找出示例里 case 表达式之后的 continuation。
2. **进阶** 让两个实参在求值时分别报出不同的错误消息。检查调用目标已知和未知时，必须先对哪个实参求值。
3. **进阶** 整数除法没有 IO 效果，为什么删掉一条结果无人使用的除法运算仍可能出错？
4. **挑战** 给抽象机加上测量代码，分别运行尾递归和非尾递归的求和程序，比较 continuation 栈的最大深度。
5. **挑战** 给确定性生成器增加一种类型正确的语言结构，并用独立的方法计算预期结果。

## 延伸阅读 {#further-reading}

- **The Essence of Compiling with Continuations** [@flanagan1993]。这篇论文提出了 A-normal form 的表示方法和理论。只要给每个中间结果取个名字，直接风格的程序也能享受到传递 continuation 的编译器带来的好处。
- **Compiling without Continuations** [@maurer2017]。我们给 ANF 加入的 join point，其表示方法和理论就出自这篇论文。借助 join point，我们可以给一段共用的 continuation 取个名字，而不必把它变成函数值。
- **Control Operators, the SECD-Machine, and the Lambda-Calculus** [@felleisen1986]。这篇论文提出了 CEK 机，也就是我们的 ANF 解释器所依据的抽象机。它用显式的 continuation 保存待完成的计算。
- **Types and Programming Languages** [@pierce2002]，第 23.6 节和第 23.7 节。这两节介绍了类型擦除的背景。类型擦除从 System F 中去掉类型，在严格求值的语言里还必须遵守求值顺序。
- **Compiling with Continuations** [@appel1992]，第 2 章和第 5 章。除了 ANF，中间表示还可以采用传递 continuation 的风格。想进一步了解这种风格，可以读读这两章。
