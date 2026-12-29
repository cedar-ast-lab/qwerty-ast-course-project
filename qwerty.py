"""AST-based maintainability checks; never imports the inspected program."""
import argparse
import ast
import json
import tokenize
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    message: str


class qwerty(ast.NodeVisitor):
    """Rule visitor required by the course naming constraint."""
    def __init__(self, path, max_lines=50, max_complexity=10):
        self.path = str(path)
        self.max_lines = max_lines
        self.max_complexity = max_complexity
        self.findings = []
        self.functions = []

    def emit(self, node, rule, message):
        self.findings.append(Finding(self.path, node.lineno, rule, message))

    def visit_ExceptHandler(self, node):
        if node.type is None:
            self.emit(node, 'Q001', 'bare except catches BaseException')
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        defaults = list(node.args.defaults) + [x for x in node.args.kw_defaults if x is not None]
        for value in defaults:
            if isinstance(value, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp)):
                self.emit(value, 'Q002', 'mutable default may share state between calls')
        length = node.end_lineno - node.lineno + 1
        complexity = function_complexity(node)
        self.functions.append({'name': node.name, 'line': node.lineno,
                               'lines': length, 'complexity': complexity})
        if length > self.max_lines:
            self.emit(node, 'Q003', f'function spans {length} lines; limit {self.max_lines}')
        if complexity > self.max_complexity:
            self.emit(node, 'Q004', f'structural complexity {complexity}; limit {self.max_complexity}')
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef


def function_complexity(node):
    """Count own-scope decisions, pruning nested functions/classes/lambdas."""
    score = 1
    def walk(current):
        nonlocal score
        if isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            return
        if isinstance(current, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.ExceptHandler)):
            score += 1
        elif isinstance(current, ast.BoolOp):
            score += len(current.values) - 1
        elif isinstance(current, ast.comprehension):
            score += 1 + len(current.ifs)
        elif isinstance(current, ast.Match):
            score += sum(not (isinstance(c.pattern, ast.MatchAs) and c.pattern.pattern is None)
                         for c in current.cases)
            score += sum(c.guard is not None for c in current.cases)
        for child in ast.iter_child_nodes(current):
            walk(child)
    for statement in node.body:
        walk(statement)
    return score


def analyze_text(source, path='<memory>', max_lines=50, max_complexity=10):
    tree = ast.parse(source, filename=str(path))
    visitor = qwerty(path, max_lines, max_complexity)
    visitor.visit(tree)
    return visitor


def scan(target, max_lines=50, max_complexity=10):
    target = Path(target)
    if not target.exists():
        raise ValueError(f'input does not exist: {target}')
    if target.is_symlink():
        raise ValueError('symbolic link input is not supported')
    files = [target] if target.is_file() else sorted(target.rglob('*.py'))
    result = {'files': [], 'findings': [], 'errors': []}
    excluded = {'.git', '.venv', 'venv', '__pycache__'}
    for file in files:
        relative = file.name if target.is_file() else file.relative_to(target).as_posix()
        if file.suffix != '.py' or file.is_symlink() or excluded.intersection(Path(relative).parts):
            continue
        try:
            with tokenize.open(file) as handle:
                source = handle.read()
            visitor = analyze_text(source, relative, max_lines, max_complexity)
            result['files'].append({'path': relative, 'lines': len(source.splitlines()),
                                    'functions': visitor.functions})
            result['findings'].extend(asdict(f) for f in visitor.findings)
        except (SyntaxError, UnicodeError, OSError, LookupError, RecursionError) as exc:
            result['errors'].append({'path': relative, 'error': type(exc).__name__, 'detail': str(exc)})
    result['summary'] = {'files': len(result['files']),
                         'functions': sum(len(f['functions']) for f in result['files']),
                         'findings': len(result['findings']), 'errors': len(result['errors'])}
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--max-lines', type=int, default=50)
    parser.add_argument('--max-complexity', type=int, default=10)
    parser.add_argument('--fail-on-findings', action='store_true')
    args = parser.parse_args(argv)
    if min(args.max_lines, args.max_complexity) < 1:
        parser.error('thresholds must be positive')
    try:
        result = scan(args.target, args.max_lines, args.max_complexity)
    except ValueError as exc:
        parser.error(str(exc))
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + '\n', encoding='utf-8')
    else:
        print(payload)
    return 2 if result['errors'] else int(args.fail_on_findings and bool(result['findings']))


if __name__ == '__main__':
    raise SystemExit(main())
