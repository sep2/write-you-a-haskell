# 附录 C　中间表示 {#appendix-c-intermediate-representations}

最终版编译器有三种可执行的中间语言。每一种都替下一个编译阶段解决了一个具体问题。这里的定义直接从第 24 章的源码中引入，这样，附录里的定义就能与实现保持一致。

| 中间表示 | 显式表示的内容 | 仍然隐含的内容 |
| :------------- | :-------------------------------------------------------- | :---------------------------------------------- |
| System F Core | 类型、字典、构造器、控制流 | 求值用的临时变量、闭包环境 |
| ANF | 求值顺序、中间结果、join point、尾调用 | 捕获的变量、函数应用的分派方式 |
| Flat | 提升后的代码、闭包字段、调用目标是否已知 | 物理存储方式、机器指令 |

## 带类型的 Core {#typed-core}

每个值标识符都带有自己的类型。类型应用会实例化类型抽象。字典实参就是普通的值实参，所以擦除 `TyLam` 和 `TyApp` 并不会把 type class 的证据也擦掉。

```rust
#![struct!("../../crates/ch24_gc/src/core.rs", Id)]
#![enum!("../../crates/ch24_gc/src/core_type.rs", Type)]
#![enum!("../../crates/ch24_gc/src/core.rs", Expr)]
```

经过 elaboration 得到的 Core 中有 `Match`。编译模式匹配时，编译器会将其消去，留下扁平的 `Case` 分支和遵循词法作用域的 `Join`/`Jump`。构造器和原语都是饱和的。跳转时必须传齐所有实参，而且跳转只能出现在对应 join point 作用域内的尾位置。一致性检查独立于源语言的类型检查器，会逐一检查这些性质。

```rust
#![enum!("../../crates/ch24_gc/src/core.rs", AltCon)]
#![struct!("../../crates/ch24_gc/src/core.rs", Alt)]
#![struct!("../../crates/ch24_gc/src/core.rs", Bind)]
#![struct!("../../crates/ch24_gc/src/core.rs", BindGroup)]
```

递归绑定组里绑定的都是函数。非递归绑定组中，各个绑定的右侧表达式按依赖顺序求值。case 的 binder 给待匹配的值取名，此时这个值已经求出。模式匹配失败和原语执行失败时，都会保留相应的源码位置。

## ANF（A-normal form） {#a-normal-form}

从作用域正确的环境中读取原子，既不会产生效应，也不会失败。每个 `Let` 都给一项严格求值的计算取名。主体的类型是 `Rc<Anf>`，因此抽象机和用于程序变换的工作表可以共享不可变的语法树。

```rust
#![enum!("../../crates/ch24_gc/src/anf.rs", Atom)]
#![struct!("../../crates/ch24_gc/src/anf.rs", Lambda)]
#![enum!("../../crates/ch24_gc/src/anf.rs", Rhs)]
#![enum!("../../crates/ch24_gc/src/anf.rs", Anf)]
```

`Ret` 把结果返回给当前的 continuation。`TailCall` 用新的函数调用取代当前调用。`Jump` 则仍在当前调用内部跳转。如果源码中的 case 不在尾位置，它的各个分支就都跳到同一个 join point，由这个 join point 代表余下的计算。迭代式 ANF 抽象机利用这几种操作之间的区别，无须在 Rust 中递归调用函数，就能执行很深的尾递归。

## Flat IR {#flat-ir}

每个 lambda 都已提升为函数。如果 lambda 捕获了值，提升后的函数就会显式表示这个 lambda 的环境。函数索引指向程序函数表中的相应条目。

```rust
#![struct!("../../crates/ch24_gc/src/flat.rs", Func)]
#![struct!("../../crates/ch24_gc/src/flat.rs", GlobalInit)]
#![struct!("../../crates/ch24_gc/src/flat.rs", Program)]
#![enum!("../../crates/ch24_gc/src/flat.rs", Rhs)]
#![enum!("../../crates/ch24_gc/src/flat.rs", Flat)]
```

调用目标已知时，调用会直接指明提升后的函数，传入的实参数量也恰好与函数的元数相符。调用目标未知时，使用 eval/apply 机制，支持饱和调用、部分应用和过饱和调用。等组内所有闭包都分配好之后，`PatchClosure` 才会初始化闭包中存放递归引用的字段。这是编译器的内部操作，绝不是源语言中用来修改数据的原语。

## 数值类型的证据与存储方式 {#numeric-evidence-and-storage}

第 23 章保留了从检查过的 Core 类型推导出的一组简单分类信息：

```rust
#![enum!("../../crates/ch24_gc/src/rep.rs", Rep)]
```

这是类型证据，不是调用约定。即使证据表明类型是 `Int` 或 `Double`，调用结果和形参也仍以机器字表示。LLVM 后端用不同的局部存储位置来区分机器字、原生数值和可重新加载的根：

```rust
#![enum!("../../crates/ch24_gc/src/llvm/values.rs", Loc)]
```

在可能发生垃圾回收的操作之后，采用复制式 GC 的后端会重新加载 `Root`。做算术运算时，原生数值可以一直留在寄存器里，直到遇到必须加标签或装箱的边界。这些边界由[运行时 ABI](appendix-d-runtime.md) 规定。
