#!/usr/bin/env python3
"""Generate the final diagnostic appendix from the compiler's stable registry."""
from pathlib import Path
import re
import sys
root = Path(__file__).resolve().parents[1]
source = (root / 'crates/ch24_gc/src/diagnostics/codes.rs').read_text()
rows = re.findall(r'\("([EW]\d{4})", "([^"]+)"\)', source)
if not rows or len({code for code, _ in rows}) != len(rows):
    raise SystemExit("invalid or duplicate error registry")
# Key by both code and English meaning: a changed definition must be
# reviewed even when the compiler keeps its stable code.
meanings = {
    ('E0001', 'invalid token'): '无效的 token',
    ('E0002', 'invalid syntax'): '语法错误',
    ('E0003', 'invalid layout'): '不符合布局规则',
    ('E0004', 'invalid projection dot'): '投影运算的点号用法有误',
    ('E0101', 'unbound variable'): '变量未绑定',
    ('E0102', 'duplicate definition'): '重复定义',
    ('E0103', 'unbound constructor or type'): '构造器或类型未绑定',
    ('E0104', 'duplicate field'): '字段重复',
    ('E0110', 'reserved operator redefined'): '重新定义了保留运算符',
    ('E0111', 'primitive outside Prelude'): '在 Prelude 之外使用了原语',
    ('E0120', 'recursive non-function binding'): '非函数的递归绑定',
    ('E0130', 'fixity without definition'): '声明了优先级和结合性，却没有相应的定义',
    ('E0201', 'type mismatch'): '类型不匹配',
    ('E0202', 'infinite type'): '无穷类型',
    ('E0203', 'signature too general'): '类型签名过于一般',
    ('E0210', 'no instance'): '找不到相应的实例',
    ('E0211', 'invalid instance methods or duplicate instance'): '实例方法无效或实例重复',
    ('E0230', 'ambiguous type'): '类型有歧义',
    ('E0240', 'record must have one constructor'): '记录类型必须有且仅有一个构造器',
    ('E0241', 'missing field'): '缺少字段',
    ('E0242', 'duplicate field binding'): '重复绑定字段',
    ('E0243', 'unknown field'): '未知字段',
    ('E0244', 'type does not declare field'): '该类型未声明此字段',
    ('E0245', 'ambiguous field access'): '字段访问有歧义',
    ('E0250', 'main must have type IO ()'): 'main 的类型必须是 IO ()',
    ('E0301', 'kind mismatch'): 'kind 不匹配',
    ('E0302', 'partially applied synonym'): '类型同义词的实参数量不足',
    ('E0303', 'cyclic synonym'): '类型同义词循环定义',
    ('W0001', 'non-exhaustive match'): '模式匹配不穷尽',
    ('W0002', 'redundant clause'): '冗余子句',
}
if set(rows) != set(meanings):
    raise SystemExit("diagnostic registry changed; update the Chinese meanings")
text = '''# 附录 E　诊断信息索引 {#appendix-e-diagnostic-index}

下表根据最终版编译器的错误注册表生成。诊断代码是稳定的标识符。主标注指出源码中触发这条诊断的位置，诊断消息和辅助标注则结合源码说明具体情况。

| 代码    | 含义                                           |
| :------ | :--------------------------------------------- |
'''
text += ''.join(f'| `{code}` | {meanings[code, description]} |\n' for code, description in rows)
text += '''
词法分析、布局规则处理和语法分析使用 `E00xx`，Renamer 使用 `E01xx`，类型检查使用 `E02xx`，kind 检查使用 `E03xx`。一个编译阶段可以报告多条诊断信息，但只要有错误，编译器驱动程序就不会再执行后续阶段。

`W0001` 提醒你，模式匹配可能遗漏了某些情况。如果能给出见证模式，诊断信息中也会列出来。`W0002` 指出哪条子句永远不会执行。编译器不会因为警告而拒绝程序。不过，如果程序执行时确实遇到了模式匹配遗漏的情况，就会引发运行时错误。

运行时错误只有错误消息，没有编译器诊断代码。错误消息以 `fun:` 开头，程序以状态码 1 退出。`exitWith` 则使用指定的退出状态码。编译器的转储信息和内部一致性检查失败时生成的报告都供开发者使用，并不构成另一套诊断 API。

如果记录字段有歧义，就给表示这条记录的表达式标注类型。如果 type class 约束有歧义，就让受约束的类型出现在结果类型中，或显式指定这个类型。对于未能求解的数值类型约束，Fun 不会选用默认类型。
'''
path = root / 'book/src/appendix-e-diagnostics.md'
if '--check' in sys.argv:
    def canonical(s):
        lines = []
        for line in s.splitlines():
            if line.startswith('|'):
                cells = [re.sub(r'-{3,}', '---', c.strip()) for c in line.split('|')]
                line = '|'.join(cells)
            lines.append(line.rstrip())
        return '\n'.join(lines)
    if not (canonical(path.read_text()) == canonical(text)):
        raise SystemExit('Run python3 scripts/error-index.py')
else:
    path.write_text(text)
