# 附录 A　表层语法 {#appendix-a-surface-syntax}

这份文法汇集了最终版 Fun 的全部语法。它描述的是按布局规则插入花括号和分号之后的源码语法。解析名称、检查 kind 和检查类型时，还要遵守下文列出的限制。相应的判断见[附录 B](appendix-b-typing.md)。

## 文法的读法 {#reading-the-grammar}

引号中的字符串表示终结符。`|` 分隔各个备选项，`[ X ]` 表示 X 可省略，`{ X }` 表示 X 可重复零次或多次。圆括号用来给文法表达式分组。方括号和花括号放在引号中时，表示括号本身所对应的 token。`varid`、`conid` 和字面量 token 的定义见下文“词法结构与布局规则”一节。如果源文件最外层没有花括号，布局规则就会为它加上一个最外层的布局块，因此两种写法共用同一条 `program` 产生式。

## 声明 {#declarations}

```text
program     ::= '{' [ topdecl { ';' topdecl } ] [ ';' ] '}'
topdecl     ::= datadecl | typedecl | classdecl | instdecl
              | fixity | sig | bind

datadecl    ::= 'data' tycon { tyvar } '=' constr
                { '|' constr } [ deriving ]
constr      ::= con { atype }
              | con '{' fielddecl { ',' fielddecl } '}'
fielddecl   ::= varid { ',' varid } '::' type
deriving    ::= 'deriving' conid
              | 'deriving' '(' conid { ',' conid } ')'
typedecl    ::= 'type' conid { tyvar } '=' type

classdecl   ::= 'class' [ context '=>' ] conid tyvar
                [ 'where' '{' [ member { ';' member } ] [ ';' ] '}' ]
member      ::= sig | bind
instdecl    ::= 'instance' [ context '=>' ] conid insthead
                [ 'where' '{' [ bind { ';' bind } ] [ ';' ] '}' ]
insthead    ::= conid | '(' conid { tyvar } ')'
              | '[' tyvar ']' | '(' ')'
              | '(' tyvar ',' tyvar [ ',' tyvar ] ')'
fixity      ::= ('infixl' | 'infixr' | 'infix') digit op { ',' op }
sig         ::= var { ',' var } '::' qualtype

bind        ::= funlhs rhs | pat rhs
funlhs      ::= var { apat } | apat varop apat
rhs         ::= '=' expr [ 'where' decls ]
              | guard '=' expr { guard '=' expr } [ 'where' decls ]
guard       ::= '|' expr
decls       ::= '{' [ localdecl { ';' localdecl } ] [ ';' ] '}'
localdecl   ::= sig | bind
```

每个记录声明有且仅有一个构造器。同一记录中的字段名不能重复，但不同的记录类型可以使用相同的字段名。实例头中的变量不能重复，实例上下文中也只能使用这些变量。运算符的优先级和结合性只能在顶层声明，优先级从 `0` 到 `9`。只有 `Eq`、`Ord` 和 `Show` 这三个 type class 的实例可以自动派生。模式绑定不能递归。去掉语法糖后，递归绑定必须是函数绑定。

## 表达式 {#expressions}

```text
expr        ::= infixexp [ '::' qualtype ]
infixexp    ::= lexp { op lexp } | '-' infixexp
lexp        ::= '\' apat { apat } '->' expr
              | 'let' decls 'in' expr
              | 'if' expr 'then' expr 'else' expr
              | 'case' expr 'of' '{' alt { ';' alt } [ ';' ] '}'
              | 'do' '{' stmt { ';' stmt } [ ';' ] '}'
              | fexp
fexp        ::= aexp { aexp }
aexp        ::= atom { projection | update }
atom        ::= var | con | literal
              | '(' expr ')'
              | '(' expr ',' expr [ ',' expr ] ')'
              | '[' [ expr { ',' expr } ] ']'
              | '[' expr '..' expr ']'
              | '(' infixexp op ')' | '(' op infixexp ')'
              | '(' PROJ_SECTION varid ')'
              | conid '{' fbind { ',' fbind } '}'
projection  ::= PROJ varid
update      ::= '{' fbind { ',' fbind } '}'
fbind       ::= varid '=' expr
alt         ::= pat ( '->' expr | guard '->' expr
                { guard '->' expr } ) [ 'where' decls ]
stmt        ::= expr | pat '<-' expr | 'let' decls

var         ::= varid | '(' varsym ')'
con         ::= conid | '(' ':' ')' | '[' ']' | '(' ')'
              | '(' ',' ')' | '(' ',' ',' ')'
op          ::= varsym | '`' varid '`' | ':'
varop       ::= varsym | '`' varid '`'
```

`do` 块的最后一条语句必须是表达式。裸构造器后面紧跟左花括号时，表示构造记录，而不是更新记录。构造记录时，每个字段都必须给出，且只能给出一次。更新记录不改变记录的类型。元组的元数只能是 2 或 3。`(- e)` 表示取负，不是右 operator section。`(&&)` 和 `(||)` 可以当作值使用，但这两个运算符不能重新定义。

字段投影和记录更新的优先级都高于函数应用。因此，`f r.x` 就是 `f (r.x)`。函数应用左结合，箭头类型右结合。遇到一连串运算符时，按当前作用域内的声明确定结合顺序，默认为 `infixl 9`。一元负号沿用 Haskell 的规则，优先级为 6。优先级相同的运算符如果结合性冲突，就必须用圆括号明确分组。

Prelude 声明了以下运算符的结合性和优先级：

| 结合性 | 优先级 | 运算符 |
| -------------- | ---------- | ------------------------------------------------------------- |
| 右结合 | 9 | `.` |
| 左结合 | 7 | `*`、`/`、`` `div` ``、`` `mod` ``、`` `quot` ``、`` `rem` `` |
| 左结合 | 6 | `+`、`-` |
| 右结合 | 6 | `<>` |
| 右结合 | 5 | `:`、`++` |
| 不结合 | 4 | `==`、`/=`、`<`、`<=`、`>`、`>=` |
| 左结合 | 4 | `<$>`、`<*>` |
| 右结合 | 3 | `&&` |
| 右结合 | 2 | `\|\|` |
| 左结合 | 1 | `>>=`、`>>` |
| 右结合 | 0 | `$` |

## 模式与类型 {#patterns-and-types}

```text
pat         ::= lpat [ ':' pat ]
lpat        ::= conid apat { apat } | '-' intlit | apat
apat        ::= varid [ '@' apat ] | '_' | con
              | conid '{' [ fpat { ',' fpat } ] '}'
              | literal | '(' pat ')'
              | '(' pat ',' pat [ ',' pat ] ')'
              | '[' [ pat { ',' pat } ] ']'
fpat        ::= varid '=' pat

qualtype    ::= [ context '=>' ] type
context     ::= pred | '(' pred { ',' pred } ')'
pred        ::= conid tyvar
type        ::= btype [ '->' type ]
btype       ::= atype { atype }
atype       ::= tycon | tyvar | '(' type ')'
              | '(' type ',' type [ ',' type ] ')'
              | '[' type ']'
tycon       ::= conid | '[' ']' | '(' ')'
              | '(' ',' ')' | '(' ',' ',' ')' | '(' '->' ')'
tyvar       ::= varid
```

同一模式向量中的模式变量不能重复。记录模式中省略的字段视为通配符。模式中的构造器必须饱和。类型同义词在使用时必须给齐所有实参，其定义不得直接或间接引用自身。Fun 不支持显式 `forall`、kind 标注、惰性模式、限定名或用户自定义的中缀构造器。

## 词法结构与布局规则 {#lexical-structure-and-layout}

标识符只使用 ASCII 字符：`varid` 匹配 `[a-z_][A-Za-z0-9_']*`，`conid` 匹配 `[A-Z][A-Za-z0-9_']*`。单独一个 `_` 是通配符。保留字如下：

```text
case class data deriving do else if in infix infixl infixr
instance let of then type where
```

遇到下列符号字符时，取连续出现的最长一串作为运算符，但下方列出的保留运算符除外。用户自定义的运算符不能以 `:` 开头。

```text
symbol characters: ! # $ % & * + . / < = > ? @ \ ^ | ~ : -
reserved operators: .. : :: = \ | <- -> @ =>
```

整数字面量可以写成十进制，也可以写成以 `0x` 开头的十六进制，数字之间可以用下划线分隔。双精度浮点数字面量含有小数点或指数，如 `1.5`、`1e10` 和 `2.5e-3`。数值前面的正负号不属于字面量 token，由语法另行处理。字符字面量用单引号括起一个 Unicode 标量值，字符串用双引号括起一段 Unicode 文本。两者都支持 `\n`、`\t`、`\\`、`\'`、`\"`、`\0` 和 `\u{…}` 这些转义序列。`literal` 可以是以下四类 token 中的任意一种：整数、双精度浮点数、字符或字符串。

行注释以 `--` 开头，后面紧跟的字符不能是符号字符。`-->` 是运算符。块注释以 `{-` 开始，以 `-}` 结束，可以嵌套。

应用布局规则之前，先看点号前后紧挨着什么，判断它是否表示字段投影。如果点号前面紧挨着变量、右定界符或字面量，后面紧挨着 `varid`，它就是 `PROJ`。如果前面紧挨着 `(`，后面紧挨着 `varid`，它就是 `PROJ_SECTION`。其余情况下，点号是普通运算符。因此，`f.g` 表示字段投影，而 `f . g` 表示函数复合。

布局规则在 `let`、`where`、`of` 和 `do` 之后插入花括号，也会给最外层没有花括号的文件补上花括号。缩进相同时，在声明或语句之间插入分号；缩进减少时，结束相应的一个或多个块。显式写出的花括号优先。即使在同一行，`in` 也会结束隐式的 `let` 块。[第 8 章](ch08-layout.md#see-the-invisible-delimiters)直接展示了插入的 token。这些词法和布局规则所依据的约定见《Haskell Report》[@haskell2010]。
