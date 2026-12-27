# 附录 B　类型规则 {#appendix-b-typing-rules}

下面这组声明式规则描述了 Fun 源语言的类型系统。我们把全书用到的判断汇集在这里，涵盖模式、绑定组、type class、记录和 IO。这些规则说明哪些程序在类型上是正确的。至于怎样找到相应的类型推导，编译器靠的是合一、层级和约束求解。Core 另有一套显式多态的类型判断，见[第 10 章](ch10-typed-core.md)。

## 怎样读一条规则 {#how-to-read-a-rule}

把形如分式的规则从下往上读，就是在提问：要得出横线下方的结论，需要证明什么？横线上方的每个前提都要证明。从上往下读，就是一个证明：根据这些前提，可以得出这个结论。没有前提的规则称为公理。括号里的名称标明这一步用的是哪条规则，并不附加任何条件 [@pierce2002]。

我们的主要判断是 $P;\Gamma\vdash e:\tau$。它的意思是，如果各变量的 type scheme 如 $\Gamma$ 所列，且 $P$ 中的 type class 谓词都成立，那么表达式 $e$ 的类型就是 $\tau$。分号用来分隔两个环境，在 Fun 源码中没有任何含义。例如：

$$
\frac{x:\mathsf{Int}\in\Gamma}
     {P;\Gamma\vdash x:\mathsf{Int}}\;\text{(Var-Int)}
$$

类型环境是一个有限映射。用 $x:\tau$ 扩展环境时，新绑定会遮蔽外层对 $x$ 的绑定。上横线表示序列，所以 $\overline{\alpha}$ 表示零个或多个类型变量。规则中带下标 $i$ 的部分对相应序列中的每一项都适用。写在规则下方的附加条件也是规则的一部分。

| 记号 | 含义 |
| ---------------- | -------------------------------------------------------- |
| $\tau$ | 单型：类型变量、类型构造器、类型应用或箭头类型 |
| $\sigma$ | 形如 $\forall\overline{\alpha}.\;Q\Rightarrow\tau$ 的 type scheme |
| $P,Q$ | type class 谓词的集合，谓词如 $\mathsf{Eq}\;\alpha$ |
| $\Gamma$ | 项变量及其 type scheme |
| $\Delta$ | 类型变量、类型构造器及其 kind |
| $S\tau$ | 对类型做避免变量捕获的代换 |
| $\mathsf{fv}(X)$ | $X$ 中的自由类型变量 |
| $P\vdash Q$ | 从已知条件 $P$ 可推出 $Q$ 中的每个谓词 |
| $\Gamma_p$ | 模式引入的单态变量 |

判断两个类型是否相同，要先展开所有实参齐备的类型同义词。两个 type scheme 如果只差绑定变量的名字，就视为相同。全局签名记录了数据构造器、记录字段、type class 和实例。以下所有规则都假定这份签名已经通过声明检查。

## kind 与类型的构成 {#kinds-and-type-formation}

kind 有两种形式：$* $ 和 $\kappa_1\to\kappa_2$。星号表示具有该类型的表达式可以有值。kind 中的箭头描述的是类型构造器，而不是项层面的函数。

$$
\frac{\alpha:\kappa\in\Delta}{\Delta\vdash\alpha:\kappa}\;\text{(K-Var)}
\quad
\frac{T:\kappa\in\Delta}{\Delta\vdash T:\kappa}\;\text{(K-Con)}
$$

$$
\frac{\Delta\vdash\tau_1:\kappa_1\to\kappa_2
      \quad\Delta\vdash\tau_2:\kappa_1}
     {\Delta\vdash\tau_1\;\tau_2:\kappa_2}\;\text{(K-App)}
$$

$$
\frac{\Delta\vdash\tau_1:*\quad\Delta\vdash\tau_2:*}
     {\Delta\vdash\tau_1\to\tau_2:*}\;\text{(K-Arrow)}
$$

项的类型和构造器各字段的类型，其 kind 都必须是 $*$。在谓词 $C\;\tau$ 中，$\tau$ 的 kind 必须与该 type class 参数的 kind 相同。因此，`Functor` 接受 kind 为 $*\to *$ 的构造器，而 `Eq` 接受 kind 为 $*$ 的类型。对属于同一分量的类型声明，我们一起推断它们的 kind。推断结束后，仍不受约束的 kind 变量都取 $*$。类型同义词的定义中有循环，或是使用类型同义词时没有给足实参，都算错误，即使后续的合一本来有可能掩盖这些问题。

## 变量、字面量与函数 {#variables-literals-functions}

$$
\frac{x:\forall\overline{\alpha}.\;Q\Rightarrow\tau\in\Gamma
      \quad P\vdash SQ}
     {P;\Gamma\vdash x:S\tau}\;\text{(Var)}
$$

这里，$S$ 把量化变量替换为 kind 相符的单型。构造器也用这条规则，所用的 type scheme 由构造器声明给出。字面量的类型固定，不带 type class 约束：

$$
\frac{}{P;\Gamma\vdash n:\mathsf{Int}}\;\text{(Int)}
\quad
\frac{}{P;\Gamma\vdash d:\mathsf{Double}}\;\text{(Double)}
$$

$$
\frac{}{P;\Gamma\vdash c:\mathsf{Char}}\;\text{(Char)}
\quad
\frac{}{P;\Gamma\vdash s:\mathsf{String}}\;\text{(String)}
$$

$$
\frac{P;\Gamma,x:\tau_1\vdash e:\tau_2}
     {P;\Gamma\vdash\lambda x.e:\tau_1\to\tau_2}\;\text{(Abs)}
$$

$$
\frac{P;\Gamma\vdash e_1:\tau_1\to\tau_2
      \quad P;\Gamma\vdash e_2:\tau_1}
     {P;\Gamma\vdash e_1\;e_2:\tau_2}\;\text{(App)}
$$

在整个 lambda 函数体内，形参都是单态的。两次实例化 `id`，可以选用不同的类型。可要是 `f` 由 lambda 绑定，两次用到它时就必须用同一个类型。如果形参是模式，要先用下文的模式规则，再用 (Abs)。

## let、泛化与类型签名 {#let-generalization-and-signatures}

$$
\frac{P,Q;\Gamma\vdash e_1:\tau_1
      \quad P;\Gamma,x:\sigma\vdash e_2:\tau_2}
     {P;\Gamma\vdash\mathsf{let}\;x=e_1\;\mathsf{in}\;e_2:\tau_2}
     \;\text{(Let)}
$$

这里，$\sigma=\forall\overline{\alpha}.\;Q\Rightarrow\tau_1$。要泛化的是在 $\tau_1$ 或 $Q$ 中自由出现、但在 $\Gamma$ 和 $P$ 中都不自由出现的变量。$Q$ 中提到的每个变量也都必须出现在 $\tau_1$ 中。求解器先归约并简化 $Q$，消解具体类型上的谓词，并解出所有字段约束。若某个变量不在当前绑定的泛化范围内，约束该变量的谓词就留在 $P$ 中。剩下的谓词如果既无法泛化，又找不到适用的实例，就要报错。这里既不采用默认类型，也没有值限制。

对于没有类型标注的递归分量，先给每个 $x_i$ 分配一个新鲜的单型 $\tau_i$，再在同一组假设下检查所有定义的右侧：

$$
\frac{P,Q;\Gamma,\overline{x:\tau}\vdash e_i:\tau_i
      \quad P;\Gamma,\overline{x:\sigma}\vdash e:\tau}
     {P;\Gamma\vdash\mathsf{let}\;\overline{x=e_i}\;\mathsf{in}\;e:\tau}
     \;\text{(Let-Rec)}
$$

以外层环境为准，把求解得到的类型一起泛化。对约束和歧义的要求与 (Let) 相同。脱糖后，所有递归绑定的右侧在语法上都必须是函数。没有类型标注的分量内部只能做单态递归。

类型标注是一项承诺。我们用新鲜的刚性变量来检验这项承诺：

$$
\frac{P,SQ;\Gamma\vdash e:S\tau}
     {P;\Gamma\vdash e:
        \forall\overline{\alpha}.\;Q\Rightarrow\tau}
     \;\text{(Signature)}
$$

这里，$S$ 把每个量化变量替换为一个 kind 相同的新鲜 Skolem 常量。这些 Skolem 常量不能随意与其他类型合一，也不能逸出到外层环境中。定义体所需的谓词必须能从 $P,SQ$ 和实例环境中推出。递归引用带类型标注的绑定时，可以使用标注指定的 type scheme，因而允许多态递归。做依赖分析时，先删去指向带类型标注的绑定的边，再将没有标注的绑定划分成分量。表达式的类型标注也按这条规则检查，检查后再将所得的 type scheme 实例化，供表达式使用。这样的标注并不会引入一等多态值。

## 模式、守卫与 case 表达式 {#patterns-guards-and-cases}

判断 $\vdash p:\tau\Rightarrow\Gamma_p$ 表示模式能匹配类型为 $\tau$ 的值，并引入 $\Gamma_p$ 中的变量。

$$
\frac{}{\vdash x:\tau\Rightarrow x:\tau}\;\text{(P-Var)}
\quad
\frac{}{\vdash\_:\tau\Rightarrow\Gamma_0}\;\text{(P-Wild)}
$$

$$
\frac{\vdash p:\tau\Rightarrow\Gamma_p}
     {\vdash x@p:\tau\Rightarrow\Gamma_p,x:\tau}\;\text{(P-As)}
$$

$$
\frac{K:\forall\overline{\alpha}.\;
          \tau_1\to ... \to\tau_n\to T\;\overline{\alpha}
      \quad\vdash p_i:S\tau_i\Rightarrow\Gamma_i}
     {\vdash K\;\overline{p}:T\;S\overline{\alpha}
          \Rightarrow\overline{\Gamma_i}}\;\text{(P-Con)}
$$

这里，$\Gamma_0$ 是空环境。各模式环境的定义域必须两两不相交。字面量模式的类型就是该字面量的固定类型，不引入任何绑定。记录模式等同于相应的构造器模式，字段按声明顺序排列，省略的字段用通配符补上。列表、元组和单元模式都使用各自通常的构造器。

$$
\frac{P;\Gamma\vdash e:\tau_s
      \quad\vdash p_i:\tau_s\Rightarrow\Gamma_i
      \quad P;\Gamma,\Gamma_i\vdash e_i:\tau}
     {P;\Gamma\vdash\mathsf{case}\;e\;\mathsf{of}\;
          \overline{p_i\to e_i}:\tau}\;\text{(Case)}
$$

$$
\frac{P;\Gamma,\Gamma_p\vdash g_j:\mathsf{Bool}
      \quad P;\Gamma,\Gamma_p\vdash e_j:\tau}
     {P;\Gamma,\Gamma_p\vdash\overline{g_j\to e_j}:\tau}
     \;\text{(Guards)}
$$

每个带守卫的分支都必须与整个 case 表达式的结果类型相同。检查某一行的 `where` 绑定时，要在该行的模式环境中使用绑定组规则。这些绑定的作用域既包括该行的守卫，也包括该行的结果表达式。对于函数定义中的各个等式，先为每一列模式引入一个形参，再逐行使用同样的判断。所有等式的元数必须一致。如果各行模式合起来仍未穷尽所有情况，或是某一行不可达，编译器就会发出警告，但我们不为此另设类型规则。无论结果类型是什么，匹配失败都可能引发运行时错误。

检查非递归模式绑定时，先检查右侧表达式和模式，要求两者的类型相同。然后以外层环境为准，按 (Let) 的条件泛化模式引入的各个 binder 的类型。这些 binder 的作用域不包括该绑定的右侧。

## 名义记录类型 {#nominal-records}

设记录声明的类型参数为 $\overline{\alpha}$。我们用 $\mathsf{field}(T,l)=\tau_l$ 表示声明中的字段类型，用代换 $S$ 将类型参数替换为相应的类型实参。使用下面任何一条规则，都必须先确定记录构造器。

$$
\frac{P;\Gamma\vdash e_i:S\tau_{l_i}}
     {P;\Gamma\vdash K\;\{\overline{l_i=e_i}\}:
        T\;S\overline{\alpha}}\;\text{(Record)}
$$

声明中的每个字段都必须恰好出现一次，也不能出现未知的字段名。字段槽位虽按声明顺序排列，求值顺序却由字段在源码中的书写顺序决定。

$$
\frac{P;\Gamma\vdash e:T\;S\overline{\alpha}
      \quad\mathsf{field}(T,l)=\tau_l}
     {P;\Gamma\vdash e.l:S\tau_l}\;\text{(Project)}
$$

$$
\frac{P;\Gamma\vdash e:T\;S\overline{\alpha}
      \quad P;\Gamma\vdash v_i:S\tau_{l_i}}
     {P;\Gamma\vdash e\;\{\overline{l_i=v_i}\}:
        T\;S\overline{\alpha}}\;\text{(Update)}
$$

更新时指定的字段名必须互不相同，且都属于 $T$。输入类型、字段类型和结果类型用的是同一个代换，所以更新记录不能改变类型参数。

推断类型时，在确定 $T$ 之前就会生成约束 $\mathsf{Has}(\tau,l,\tau_r)$。如果只有一种记录声明了字段 $l$，就选用这种记录，并为它引入新鲜的类型参数。否则，就等到 $\tau$ 的头部构造器确定下来。泛化之前，求解器会反复执行这一过程。到这时，如果仍然无法确定某个字段属于哪种记录，就算有歧义（`E0245`），即使结合整个程序，按某种解释或许能选出一种记录。字段约束绝不会进入 type scheme。检查 `(.l)` 时把它当作 `\r -> r.l`，所以它也受同样的限制。

## type class 谓词的蕴涵与声明 {#class-entailment-and-declarations}

$$
\frac{\pi\in P}{P\vdash\pi}\;\text{(Given)}
\quad
\frac{P\vdash C\;\tau\quad C\text{ 的超类是 }D}
     {P\vdash D\;\tau}\;\text{(Super)}
$$

$$
\frac{\mathsf{instance}\;Q\Rightarrow C\;\tau
      \quad P\vdash SQ}
     {P\vdash C\;S\tau}\;\text{(Instance)}
$$

最后一条规则使用一个已声明的实例，并选取一个符合 kind 要求的代换，使实例头与待证谓词匹配。要推出一组谓词，就必须能推出其中的每一个。从字典中投影出父类字典时，以及应用实例时，我们还会构造出 elaboration 所需的字典证据。

每个 type class 有一个参数。方法签名可以提到这个参数，但不能另加自己的约束。方法中的其他类型变量都隐式量化。检查默认方法时，把该 type class 的谓词作为已知条件，检查实现是否符合方法声明的类型。type class 之间的继承关系不能成环。

实例头中的类型必须是把一个类型构造器应用于零个或多个互不相同的变量所得的类型。实例上下文只能约束这些变量。任意两个实例头都不能重叠。检查每个方法时，先把 type class 中的方法签名特化到该实例头，再以实例上下文为已知条件，按特化后的签名检查。所需的父类字典也必须都能取得。实例中省略的方法必须有默认实现。自动派生的实例也要经过同样的检查。

数据类型声明为每个构造器引入一个 type scheme，其中的类型参数都受全称量化。构造器依次以各字段的类型为参数类型，结果类型就是所声明的数据类型。这门语言没有存在量化变量、GADT 等式，也不允许为单个构造器指定 type class 上下文。

## 语法糖、IO 与完整程序 {#sugar-io-and-whole-programs}

下面这些语法形式没有各自专用的类型推断机制。它们的类型由展开后的形式决定：

| 表层语法 | 如何确定类型 |
| ------------------------ | ----------------------------------------------------- |
| `if b then x else y` | `b : Bool`，两个分支的类型相同 |
| `a && b`、`a \|\| b` | 两个操作数的类型都是 `Bool`，采用短路求值 |
| `a + b` 及其他运算符表达式 | 按运算符的 type scheme 检查函数应用 |
| `-e` | 应用 `negate` |
| `(e op)`、`(op e)` | 展开为 lambda 表达式，把新引入的形参传给运算符 |
| `[a..b]` | `enumFromTo a b`，上下界的类型都是 `Int` |
| 列表、元组、单元 | 应用各自的数据构造器 |
| `where` | 局部绑定组 |

对于 Monad 的类型构造器 $m:*\to *$，一次绑定需要一个类型为 $m\;\alpha$ 的动作，以及一个结果类型为 $m\;\beta$ 的 continuation：

$$
\frac{P\vdash\mathsf{Monad}\;m
      \quad P;\Gamma\vdash e:m\;\alpha
      \quad\vdash p:\alpha\Rightarrow\Gamma_p
      \quad P;\Gamma,\Gamma_p\vdash s:m\;\beta}
     {P;\Gamma\vdash\mathsf{do}\;\{p\leftarrow e;\;s\}:m\;\beta}
     \;\text{(Do-Bind)}
$$

表达式语句用 `>>`，`let` 语句用绑定规则，最后一个表达式给出整个语句块的结果。如果绑定中的模式有可能匹配失败，就把这一步展开为 case 表达式，匹配失败时调用 `error`。这里没有 `MonadFail` 约束。

在源语言的类型检查器看来，`IO` 是抽象的，kind 为 $*\to *$。它是 `Monad` 的实例，但源程序不能把 `IO a` 和 `() -> a` 视为同一类型。只有到了 elaboration 阶段，这种表示才会显露出来。带副作用的原语只有在编译 Prelude 时才可见。

检查一个完整程序时，要先检查各项声明的 kind，验证 type class 环境，再按依赖顺序检查各个绑定分量，最后解出所有剩余约束。程序入口点的类型必须是 `IO ()`。任何 type class 约束或字段约束都不能悬而未决。执行入口动作之前，先按依赖顺序执行各个顶层初始化表达式。这些求值要求补充了类型规则：程序通过了类型检查，并不意味着它一定会终止，也不意味着它不会显式触发运行时错误。
