# 第 11 章　数据类型与模式匹配 {#chapter-11-datatypes-and-pattern-matching}

> **新增文件**
>
> - `src/data.rs`
> - `src/syn.rs`
> - `src/desugar.rs`
>
> **修改的文件**
>
> - `src/typecheck.rs`
> - `src/core.rs`
> - `src/elaborate.rs`
> - `src/ast.rs`
> - `src/core_lint.rs`
> - `src/core_type.rs`
> - `src/eval.rs`
> - `src/fixity.rs`
> - `src/layout.rs`
> - `src/lexer.rs`
> - `src/lib.rs`
> - `src/main.rs`
> - `src/parse.rs`
> - `src/rename.rs`
> - `src/renamed.rs`
> - `src/session.rs`
> - `src/types.rs`

## 本章要解决的问题 {#motivation}

只靠整数和函数，我们已经走了很远。不过，也该来构造些像样的数据结构了。一棵二叉树可以是空树，也可以由一个值和两棵子树组成。一次查找可能失败，也可能返回一个结果。有了代数数据类型，我们就能直接表达这些情况，不必特意发明某个值来表示“这里什么也没有”。

要把这些值拆开，用模式匹配也同样直接。数据是什么形状，程序就写成什么形状。这是函数式编程的妙处之一。从现在起，我们会经常用到模式匹配。

我们先按模式在源码中出现的顺序逐一尝试匹配。这样一来，模式匹配的含义就很清楚了。到了第 16 章，我们会把同样的模式匹配编译成适合生成本机代码的决策树。

## 现在能写些什么 {#the-language-now}

数据类型声明引入名义类型及其构造器。构造器对实参严格求值，构造器本身则可以像柯里化函数一样传来传去。

```fun
data Tree a = Empty | Node (Tree a) a (Tree a)

size Empty = 0
size (Node left _ right) = 1 + size left + size right

main = size (Node Empty 42 Empty)
```

把 `size` 的定义和数据类型的声明放在一起读一读。遇到 `Empty`，就计 0 个节点。遇到 `Node`，就计 1 个节点，再加上左右两棵子树各自的节点数。函数的定义几乎逐字照着数据的定义写了下来。妙就妙在这里。即使树的结构复杂得多，这个办法也一样管用。

要把一棵树左右翻转，写法也一样直接。

```fun
data Tree a = Empty | Node (Tree a) a (Tree a)

mirror Empty = Empty
mirror (Node left x right) = Node (mirror right) x (mirror left)

main = mirror (Node Empty 1 (Node Empty 2 Empty))
```

注意，`mirror` 从来不查看 `x` 的值。它的类型是 `Tree a -> Tree a`，所以不管树中元素是什么类型，都能用这个函数。递归改变的是树的形状，树中的值则原封不动。

定义等式里可以有嵌套的构造器模式、字面量、通配符和 as 模式。列表、二元组、三元组和单元都有专门的语法。守卫的类型必须是 `Bool`。如果所有守卫都不成立，就接着尝试匹配下一条等式。

```fun
select all@(x : xs) | x < 0 = xs
select all = all

main = select [-1,2,3]
```

`where` 块属于整条等式，其中的局部声明对每个守卫都可见。`case` 的分支也可以带守卫和 `where` 块。我们还可以在 lambda 的形参位置写模式，也可以写严格求值的非递归模式绑定，例如 `let (x,y) = (20,22) in x + y`。目前，类型仍然是一阶的。数据类型参数的 kind 是 `*`，所以 `Tree Int` 这样的写法是合法的，但要像 `f Int` 这样把类型参数应用于另一个类型，还得等到第 13 章。

最初的 Prelude 就是把下面这段 Fun 源码直接嵌入编译器得到的：

```fun
{{#include ../../crates/ch11_data/prelude.fun}}
```

## 原理 {#theory}

数据类型声明为每个构造器给出一个多态的 type scheme。例如，`Node` 的类型是 `Tree a -> a -> Tree a -> Tree a`，其中的 `a` 由全称量词约束。每次用到构造器，都要用新的元变量实例化它的 type scheme，和用到多态函数时一样 [@haskell2010; @pierce2002]。

假设我们用模式 `Just x` 匹配 `Just 42`。待匹配的值的类型是 `Maybe Int`。我们把 `Just` 实例化为 `a -> Maybe a`，再把它的结果类型与待匹配的值的类型合一，就确定了 `a` 是 `Int`。因此，在这个分支里，`x` 绑定到这个字段，类型就是 `Int`。匹配 `Nothing` 则不引入任何绑定。两个分支的结果类型仍须相同。下面的模式规则写出了这一过程，也列出了进入分支主体时新增的绑定。

构造器各字段的类型实例化之后，模式判断给出各个子模式引入的绑定：

$$
\frac{K : \tau_1 \to \tau_2 \to T \quad \Gamma \vdash p_1 : \tau_1 \Rightarrow \Delta_1 \quad \Gamma \vdash p_2 : \tau_2 \Rightarrow \Delta_2}{\Gamma \vdash K\;p_1\;p_2 : T \Rightarrow \Delta_1,\Delta_2}\;\text{(Constructor pattern)}
$$

合并各个子模式的环境时，同一个名字不能绑定两次。检查每一行的模式时，我们用的都是同一组待匹配表达式的类型。无论匹配成功后选中哪个右端表达式，结果类型都必须相同。此外，守卫的类型还必须能与 `Bool` 合一。

Fun 先对各个字段求值，再构造出值。如果整个模式匹配失败，就会引发运行时错误。Fun 既没有惰性模式，也不会把构造器字段的求值推迟到以后。要对模式不穷尽或有冗余的情况发出警告，还得另做一次分析。等到编译模式匹配时，我们再来实现这些警告 [@maranget2007]。

## 实现 {#implementation}

### 先声明名字，再检查字段 {#declaring-names-before-checking-fields}

`data.rs` 先为所有类型分配类型头，再转换各个构造器的字段类型。这样，数据类型之间就可以相互递归。编译器用一张不可变的表保存每个类型的元数、每个构造器的 type scheme，以及按声明顺序分配的标签。名字重复、字段类型中有未绑定的变量、类型的元数不对，这些问题都会在开始推断表达式的类型之前报出来。

Renamer 解析表达式和模式中的名字时，把构造器名和普通变量名分开处理。每一行里的模式变量都会得到新的标识。随后，Renamer 遍历这一行的守卫和右端表达式时，作用域里既有这些变量，也有这一行的局部声明。

### 把表层语法转换成 Syn {#lowering-syntax-into-syn}

从 Renamer 到类型推断之间，还有一个独立的编译阶段，由 `desugar.rs` 实现。列表和元组转换成构造器应用。`if` 转换成两行模式匹配，分别匹配 `True` 和 `False`。中缀形式的 `&&` 和 `||` 先转换成条件表达式。用作一等值时，这两个运算符就是经过 eta 展开的普通函数。应用这些函数时，实参按 call-by-value 策略求值。

如果一个定义只有一条等式，而且用的全是变量模式，就可以用普通的 lambda 和 let 来表示。其他情况下，我们为每个形参引入一层 lambda，最里面是一次模式匹配：

```rust
{{#include ../../crates/ch11_data/src/desugar.rs:equations-match}}
```

对于严格求值的模式绑定，我们只做一次模式匹配检查，把绑定的各个值打包成一组嵌套的二元组，再通过投影分别取出。右端表达式只求值一次。Renamer 处理右端表达式时，会暂时隐藏这个模式新绑定的名字，所以右端表达式仍能引用外层的同名绑定。顶层的模式绑定即使没人用，也照样会执行，匹配也可能失败。

### 推断构造器模式的类型 {#inferring-constructor-patterns}

类型检查器将构造器的 type scheme 实例化，沿着函数类型的箭头逐个拆出字段类型，再把余下的结果类型与待匹配表达式的类型合一。随后，类型检查器按实例化后各字段的类型检查相应的子模式：

```rust
{{#include ../../crates/ch11_data/src/typecheck.rs:constructor-pattern}}
```

模式变量以单型加入这一行的环境。局部绑定则保留通常的 let 多态性。除了 System F 的 elaboration 原本就需要的实例化元数据，类型检查器还会记录表达式和模式中各个 binder 的类型。

### 扩展 Core 和一致性检查 {#extending-core-and-lint}

在 elaboration 阶段，编译器把用作值的构造器 eta 展开成 lambda，函数体是实参齐备的 `Con` 节点。借助严格求值的 let 绑定，编译器保证按源码顺序对待匹配的各个表达式求值，每个只求值一次。在引入决策树编译器之前，Core 一直保留嵌套模式：

```rust
{{#include ../../crates/ch11_data/src/core.rs:nested-match}}
```

Core Lint 会独立检查构造器的类型实参、字段个数和字段类型。遇到构造器模式，它先从待匹配的值的类型中取出类型实参，用来实例化构造器声明，再逐个检查 binder。守卫必须是布尔类型，每一行的结果类型都必须与这次模式匹配声明的结果类型一致。为了测试这些检查，我们直接用不合法的 Core 作为输入，不先让表层语言的类型推断器验证这些输入。

### 逐行执行匹配 {#executing-rows}

解释器从左到右对构造器的字段求值。匹配时，解释器面对的是已经求出的值。它递归地检查构造器和字面量，遇到变量模式和 as 模式，就把相应的绑定加入这一行独有的环境：

```rust
{{#include ../../crates/ch11_data/src/eval.rs:match-pattern}}
```

模式匹配失败，就丢弃这一行的环境，尝试下一行。匹配成功，就对这一行 `where` 块里的各组绑定分别求值一次，再依次检查守卫。如果所有守卫都不成立，就接着尝试下一行。如果所有行都试过了，仍然没有选中任何一个右端表达式，解释器就报告 `fun: pattern match failure at FILE:LINE:COL`，并以状态码 1 退出。

打印值时，解释器会考虑构造器的优先级，所以嵌套应用会打印成 `Just (Left 3)`。列表和元组沿用表层语言的写法。字符列表会打印成 `['a','b']`，而原语字符串仍用双引号括起来。

## 运行示例 {#running-it}

```text
$ cd crates/ch11_data
$ cargo run -q -- run tests/programs/data/tree.fun --lint
(True,False)
$ cargo run -q -- dump --pass=syn tests/programs/data/bool-data.fun
nonrec { not#9 = (lambda $match#11 (match $match#11 [ (True) -> False ] [ (False) -> True ])); }
nonrec { main#10 = (app (app (,) (app not#9 True)) (app not#9 False)); }
$ cargo test --test data
```

不妨试试守卫不成立时，匹配是怎样继续下去的。让第一条等式的模式匹配成功，守卫却不成立，再检查程序是不是接着执行了下一条等式。还可以在顶层写一个没人用、匹配又会失败的模式绑定。既然是严格求值，就不能因为“没人用”而省掉这次匹配。平常遍历一棵树，一切顺利时未必会碰到这些情况，正好用这几个例子检验一下。

## 练习 {#exercises}

1. **入门** 定义一个左右翻转二叉树的函数，用一棵不对称的树测试它。
2. **进阶** 解释下面两种情况引发的类型错误：构造器模式给出的字段太少；两条等式返回的值类型不同。
3. **进阶** 写两个守卫，让它们都不成立，使匹配继续到后面的等式。把两个守卫共有的计算移到 `where` 中，查看输出的 Syn。
4. **挑战** 比较严格求值的模式绑定和 Haskell 的普通模式绑定。写一个程序，让它在两种语义下的终止行为或出错行为有所不同。
5. **挑战** 设计一个一致性检查测试，交换构造器中两个类型不同的字段，保持字段总数不变。

## 延伸阅读 {#further-reading}

- **Haskell 2010 Language Report** [@haskell2010]，第 3.17 节和第 4.2 节。这两节定义了 Fun 沿用的数据类型声明和模式匹配规则。匹配时从上到下逐个尝试分支，如果一个分支的所有守卫都不成立，就接着尝试下一个分支。
- **Types and Programming Languages** [@pierce2002]，第 11.10 节和第 20 章。这两处介绍了变体类型和递归类型的基础知识。代数数据类型正是把这两个想法结合在了一起。
- **Warnings for Pattern Matching** [@maranget2007]。这篇论文给出了我们在第 16 章用来生成模式匹配警告的算法，能检测出遗漏的情况和无用的子句。
- **Compiling Pattern Matching to Good Decision Trees** [@maranget2008]。这篇论文介绍了我们在第 16 章采用的编译方法，把一次模式匹配的各行编译成一棵决策树。
