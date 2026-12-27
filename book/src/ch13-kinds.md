# 第 13 章　kind 与类型构造器 {#chapter-13-kinds-and-type-constructors}

> **新增文件**
>
> - `src/kinds.rs`
>
> **修改的文件**
>
> - `src/types.rs`
> - `src/typecheck.rs`
> - `src/core_lint.rs`
> - `src/ast.rs`
> - `src/core.rs`
> - `src/core_type.rs`
> - `src/data.rs`
> - `src/elaborate.rs`
> - `src/lexer.rs`
> - `src/lib.rs`
> - `src/main.rs`
> - `src/parse.rs`
> - `src/rename.rs`

## 本章要解决的问题 {#motivation}

`Int` 描述的是值，`Maybe Int` 也是。可单独一个 `Maybe` 还得再接收一个类型，才能描述值。我们已经知道怎么处理这种情况了：数一数数据类型有几个参数就行。可要是其中一个参数本身也像 `Maybe` 一样呢？

来看一个类型为 `f a` 的字段。这里，`f` 必须能接收一个类型，而 `a` 就是传给它的那个类型。我们得有个办法来描述两者各自扮演的角色。这样的描述就叫作 *kind*。一看 kind 的写法，我们就能松口气了：还是熟悉的箭头和 `*`，不像普通类型那样花样繁多。

要用的办法，我们大半也都熟悉。先前我们怎么解方程推断类型，现在就怎么解方程推断 kind。这就是个好例子：写编译器时想出的好点子，换个地方又派上了用场。

## 现在能写些什么 {#the-language-now}

```fun
data Wrap f a = Wrap (f a)

unwrap :: Wrap Maybe Int -> Maybe Int
unwrap (Wrap x) = x

main = unwrap (Wrap (Just 42))
```

`Wrap` 的 kind 是 `(* -> *) -> * -> *`。先别急着看推断代码，我们来推一推这些箭头都是哪儿来的。

```fun
type Pair a = (a,a)

type Count = Int

addPair :: Pair Count -> Count
addPair (x,y) = x + y

main = addPair (20,22)
```

类型同义词既不引入构造器，也不引入新的运行时表示。使用类型同义词时，必须给足所有实参，哪怕在同一位置换成部分应用的数据类型构造器，kind 也能对得上。同义词定义中不允许有循环，哪怕涉及循环的同义词根本没用到也不行。`E0301` 表示 kind 不匹配，`E0302` 表示类型同义词的实参没给足，`E0303` 表示同义词定义有循环。只要所在位置允许相应的 kind，类型构造器 `[]`、`(,)`、`(,,)` 和 `(->)` 就可以不带实参单独出现。

## 原理 {#theory}

`Maybe :: * -> *` 的读法跟函数类型差不多。它接收一个描述值的类型，产生另一个描述值的类型。把它应用于 `Int :: *`，就得到 `Maybe Int :: *`。下面这条应用规则说明了这一步是怎么推断 kind 的。

$$
\frac{\Gamma \vdash f : \kappa \to \sigma \quad \Gamma \vdash a : \kappa}
{\Gamma \vdash f\ a : \sigma}\;\text{(Application)}
$$

### 从一个字段推起 {#follow-one-field}

在 `data Wrap f a = Wrap (f a)` 中，字段的类型 `f a` 必须能描述值，所以它的 kind 是 `*`。先给 `a` 一个未知的 kind `k`。根据应用规则，`f` 的 kind 就必须是 `k -> *`。从这个字段只能推断出这么多。等整组声明都检查完了，`k` 仍然没有确定下来，我们就把它默认设为 `*`。

现在从左到右读一遍声明中的参数。`Wrap` 先接收一个 kind 为 `* -> *` 的 `f`，再接收一个 kind 为 `*` 的 `a`，最后产生一个描述值的类型。这样就得到了 `(* -> *) -> * -> *`。`Wrap Maybe Int` 的两个实参都恰好符合要求。`Wrap Int Int` 则在第一个实参上就出了错，因为 `Int` 不能接收类型实参。

这些工作大多由我们熟悉的合一器来做。只是现在箭头连接的不再是类型，而是 kind。遇到递归声明时，我们先给每个声明头暂定一个 kind，检查完有依赖关系的整组声明，再给仍未确定的 kind 取默认值。要是过早取了默认值，等另一个字段给出约束时，我们可能已经做出了决定。

函数的每个参数类型和返回类型的 kind 都必须是 `*`。构造器各字段的类型也必须有 kind `*`。还没应用于实参的类型构造器 `Maybe` 本身不能充当任何值的类型。这里对 kind 和类型的区分，沿用了 Pierce [@pierce2002] 介绍高阶类型运算符时的讲法。Fun 会推断 kind，但不引入类型层面的 lambda 表达式，也不引入显式的 kind 标注。

代换类型同义词时，我们遵循 Haskell 语言报告的约定，要求同义词必须完全应用 [@haskell2010]。展开同义词定义之前，先展开它的实参。这样，像 `Id (Id Int)` 这样的写法就能通过检查，我们不会因为同一个名字出现了两次，就误以为声明之间有循环。展开时，我们用一个栈记录正在展开的定义，借此检测真正的递归。

## 实现 {#implementation}

类型给项分类，kind 则以同样的方式给类型构造器分类。为了推断出各个类型构造器的 kind，我们在实现中把 kind 合一、occurs check 和依赖排序结合起来。

```rust
{{#include ../../crates/ch13_kinds/src/kinds.rs:kind}}
```

`Store::unify` 沿着已有的解逐步查找，比较箭头结构。如果某个元变量的候选解里出现了这个元变量本身，就拒绝这个解。只有把同一个依赖分量内各个声明的字段都检查完，`finish` 才会给尚未求出解的存储单元填入默认值。

```rust
{{#include ../../crates/ch13_kinds/src/kinds.rs:kind-unify}}
```

处理声明时，我们先把所有声明头都登记到表里，再复用第 9 章实现的 Tarjan 算法。等表里的 kind 都确定下来，我们就可以据此推断类型签名隐式引入的各个变量的 kind。不可变的数据类型环境负责检查同义词的用法是否合法，并把展开后的语法转换成类型推断所用的类型表示。

类型存储现在为每个元变量都记录了一个 kind。实例化 type scheme 时，除了要用新变量替换其中量化的变量，还要一并复制这些变量的 kind。要把 `f a` 和 `Maybe Int` 合一，我们把两边最外层的那次应用分别拆开，解得 `f = Maybe` 和 `a = Int`。合一算法本身并不要求其中任何一个变量一定代表值的类型。

Core 维护着一张 kind 表，以每个类型 binder 的唯一标识为键。Core Lint 根据这张表独立检查应用、构造器实参和函数类型两端的类型。如果一个内部类型变量没有出现在外层的任何一个 type scheme 中，编译器就会为它选取一个 kind 合适的闭合类型作为见证。这些类型常量只在编译器内部使用，既没有对应的值，也没有对应的源码写法，到了类型擦除时就会消失。第 10 章里我们用 `Int` 作见证，现在把这个办法推广到了 `Int` 不适用的那些 kind 上。

## 运行示例 {#running-it}

```text
$ cd crates/ch13_kinds
$ cargo run -q -- run tests/programs/kinds/wrapper.fun --lint
Just 42
$ cargo run -q -- dump --pass=types tests/programs/kinds/wrapper.fun
main : Maybe Int
$ cargo run -q -- check tests/programs/kinds/synonym-self.fun
E0303
```

最后一条命令拒绝了含有循环的同义词定义。接下来，试试部分应用的数据类型构造器，再试试部分应用的类型同义词。前者在需要高阶 kind 的地方能派上用场，后者却过不了同义词规则这一关。即使两者看起来还缺一样多的实参，也不意味着它们就能互换。

## 练习 {#exercises}

1. **入门** 推断 `data Compose f g a = Compose (f (g a))` 中类型构造器的 kind。
2. **进阶** 解释为什么 `data Bad f = Bad (f f)` 通不过 occurs check。
3. **进阶** 选一组相互依赖的声明，逐步追踪编译器是怎么推断它们的 kind 的。
4. **挑战** 找出一个项，使编译器在 elaboration 时需要用到 kind 为 `* -> *` 的内部见证，再查看 Core 中相应的应用。

## 延伸阅读 {#further-reading}

- **Haskell 2010 Language Report** [@haskell2010]，第 4.2 节和第 4.6 节。这两节定义了我们采用的类型同义词规则和 kind 推断规则：同义词必须完全应用，凡是未能确定的 kind 都默认为 `*`。
- **Types and Programming Languages** [@pierce2002]，第 29 章和第 30 章。这两章介绍了类型运算符和 System F-omega 的背景知识。它们在类型层面引入了函数，而 Fun 在这一层只有构造器。
