"""Excertos editoriais: omite apoio, preservando os núcleos numéricos integrais."""
import ast
import hashlib
from pathlib import Path

CORE = {
    'src/motorhome/solar.py', 'src/motorhome/reconciliacao.py',
    'src/motorhome/despacho_diario.py', 'src/motorhome/cabos_polares.py',
    'src/motorhome/cabo_hv.py', 'src/motorhome/cabine.py',
    'src/motorhome/sistemas_termicos.py', 'src/motorhome/freios_axisimetricos.py',
    'src/motorhome/bateria_carga.py', 'src/motorhome/hidraulica.py',
    'src/motorhome/radiador_cruzado.py', 'src/motorhome/protecoes.py',
    'relatorio/revisar_viagem.py',
}
OUTPUT_METHODS = {'write_text', 'write_bytes', 'to_csv', 'to_json', 'mkdir',
                  'savefig', 'legend', 'grid', 'tight_layout', 'set_title',
                  'set_xlabel', 'set_ylabel', 'set_xlim', 'set_ylim',
                  'set_xticks', 'set_yticks', 'plot', 'scatter', 'imshow',
                  'contourf', 'colorbar', 'bar', 'barh', 'axhline', 'axvline',
                  'axvspan', 'fill_between', 'text', 'annotate', 'step'}


def qualified(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return qualified(node.value) + '.' + node.attr
    if isinstance(node, ast.Subscript):
        return qualified(node.value)
    return ''


def removable(node):
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return True
    if isinstance(node, ast.If) and '__name__' in ast.unparse(node.test):
        return True
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return node.name.startswith(('plot_', 'draw_', 'save_'))
    if isinstance(node, ast.Expr):
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return True
        if isinstance(node.value, ast.Call):
            name = qualified(node.value.func)
            return (name in {'print', 'sys.path.insert', 'matplotlib.use'}
                    or name.startswith(('plt.', 'fig.', 'ax.', 'axes.'))
                    or name.rsplit('.', 1)[-1] in OUTPUT_METHODS)
    if isinstance(node, (ast.Assign, ast.AnnAssign)) and isinstance(node.value, ast.Call):
        name = qualified(node.value.func)
        return name in {'plt.subplots', 'plt.figure', 'argparse.ArgumentParser'} or name.endswith('.parse_args')
    if isinstance(node, (ast.For, ast.While, ast.If, ast.With)):
        children = node.body + getattr(node, 'orelse', [])
        return bool(children) and all(removable(child) for child in children)
    return False


def excerpt(root, name):
    path = root / name
    lines = path.read_text().splitlines()
    if path.suffix != '.py' or name in CORE:
        return {'display_mode': 'full', 'display_lines': len(lines)}
    tree = ast.parse(path.read_text())
    intervals = []

    def visit(node):
        if removable(node):
            start = min([node.lineno] + [d.lineno for d in getattr(node, 'decorator_list', [])])
            intervals.append((start, node.end_lineno))
            return
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.stmt):
                visit(child)
            elif isinstance(child, (ast.ExceptHandler, ast.match_case)):
                for statement in child.body:
                    visit(statement)
    for node in tree.body:
        visit(node)
    merged = []
    for first, last in sorted(intervals):
        if merged and all(not line.strip() or line.lstrip().startswith('#')
                          for line in lines[merged[-1][1]:first - 1]):
            merged[-1] = (merged[-1][0], last)
        else:
            merged.append((first, last))
    output, cursor = [], 0
    for first, last in merged:
        output.extend(lines[cursor:first - 1])
        indent = lines[first - 1][:len(lines[first - 1]) - len(lines[first - 1].lstrip())]
        output.append(indent + '...')
        cursor = last
    output.extend(lines[cursor:])
    text = '\n'.join(output) + '\n'
    # Ellipses stand for whole statements; clipping must not break a formula,
    # control header, multiline expression or indentation structure.
    compile(text, name + ' [excerto]', 'exec')
    target = Path('relatorio/codigos_apendice') / name
    (root / target).parent.mkdir(parents=True, exist_ok=True)
    (root / target).write_text(text)
    return {'display_mode': 'excerpt', 'excerpt_path': target.as_posix(),
            'display_lines': len(output), 'omitted_ranges': merged,
            'excerpt_sha256': hashlib.sha256(text.encode()).hexdigest()}
