"""Prepara fontes editoriais autossuficientes para Overleaf (pdfLaTeX).

Usa o recorder .fls de uma compilação válida do relatório para incluir apenas
os arquivos efetivamente lidos. Não recalcula modelos nem executa Python no TeX.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'relatorio'


def build(destination):
    recorder = REPORT / 'relatorio.fls'
    if not recorder.exists():
        raise FileNotFoundError('Compile primeiro: latexmk -cd -pdf relatorio/relatorio.tex')
    code_index = json.loads((REPORT / 'dados_revisao/indice_codigos_anexo.json').read_text())
    files = {}
    mapping = []
    for line in recorder.read_text().splitlines():
        if not line.startswith('INPUT '):
            continue
        path = (REPORT / line[6:]).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            continue
        if path.suffix in ('.aux', '.toc', '.out', '.log', '.fls', '.fdb_latexmk'):
            continue
        relative = path.relative_to(ROOT).as_posix()
        if path.suffix == '.tex' and path.is_relative_to(REPORT):
            target = path.relative_to(REPORT).as_posix()
            if target == 'relatorio.tex':
                target = 'main.tex'
        elif path.is_relative_to(REPORT / 'figuras'):
            target = path.relative_to(REPORT).as_posix()
        else:
            target = 'codigos/' + relative
        content = path.read_bytes()
        if path.name == 'anexo_codigos.tex':
            # Displayed repository paths and all code bytes/hashes stay intact.
            text = content.decode()
            text, count = re.subn(
                r'(\\lstinputlisting\[[^\n]*?\]\{)\.\./',
                lambda match: match[1] + 'codigos/', text)
            assert count == len(code_index), f'Listagens: {count}; índice: {len(code_index)}'
            content = text.encode()
        elif path.name == 'relatorio.tex':
            text = content.decode()
            text = text.replace('a 4paper', 'a4paper')
            text = text.replace('% Compilar: latexmk -pdf relatorio.tex   (requer texlive-lang-portuguese e texlive-science)',
                                '% Overleaf: documento principal main.tex; compilador pdfLaTeX.')
            text = text.replace('% Figuras: .venv/bin/python relatorio/gerar_figuras.py (na raiz do repositório)',
                                '% Figuras e tabelas já incluídas; editar o LaTeX e recompilar.')
            content = text.encode()
        files[target] = content
        mapping.append({'source': relative, 'target': target,
                        'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                        'package_sha256': hashlib.sha256(content).hexdigest()})
    code_index = json.loads((REPORT / 'dados_revisao/indice_codigos_anexo.json').read_text())
    for item in code_index:
        path = 'codigos/' + item['path']
        if path not in files:
            source = ROOT / item['path']
            files[path] = source.read_bytes()
            mapping.append({'source': item['path'], 'target': path,
                            'source_sha256': item['sha256'],
                            'package_sha256': hashlib.sha256(files[path]).hexdigest()})
        assert path in files, f'Código ausente: {path}'
        assert hashlib.sha256(files[path]).hexdigest() == item['sha256'], path
    # Include the canonical inputs as useful editable references, without the
    # simulation archives or their large CFD fields.
    for source, target in [
        ('config/parametros_globais.yaml', 'dados/parametros_globais.yaml'),
        ('entregas/integrado_maxeon1560_cfd_modificado/parametros_resolvidos.json',
         'dados/parametros_resolvidos.json'),
        ('relatorio/dados_revisao/indice_codigos_anexo.json', 'dados/indice_codigos_anexo.json'),
        ('relatorio/dados_revisao/fechamento_montagem/entradas.json','dados/fechamento_montagem/entradas.json'),
        ('relatorio/dados_revisao/fechamento_montagem/resultados.json','dados/fechamento_montagem/resultados.json'),
        ('relatorio/dados_revisao/fechamento_viagem/resultados.json','dados/fechamento_viagem/resultados.json'),
        ('relatorio/dados_revisao/potencias_servicos_finais/resultados.json','dados/potencias_servicos_finais/resultados.json'),
    ]:
        files[target] = (ROOT / source).read_bytes()
        mapping.append({'source': source, 'target': target,
                        'source_sha256': hashlib.sha256(files[target]).hexdigest(),
                        'package_sha256': hashlib.sha256(files[target]).hexdigest()})
    assert 'main.tex' in files
    assert not any(name.startswith('/') or '..' in Path(name).parts for name in files)
    readme = '''AURORA SOLAR — PROJETO EDITÁVEL PARA OVERLEAF

Importe este ZIP como um novo projeto no Overleaf.
Documento principal: main.tex. Compilador: pdfLaTeX.
Se o Overleaf não detectar o principal automaticamente, selecione main.tex.
A compilação local foi conferida com TeX Live 2023; não requer shell-escape,
Python, OpenFOAM, download de dados ou bibliografia externa para compilar.

ONDE EDITAR
- main.tex: preâmbulo, introdução, metodologia, boa parte do projeto técnico,
  simulações, síntese, conclusão e referências (ambiente thebibliography).
- revisao_bibliografica.tex, aerodinamica.tex, viagem_7000.tex e
  fundamentacao_matematica.tex: seções separadas.
- capa.tex e autores.tex: capa e identificação do grupo.
- apendice_memorias.tex e anexo_codigos.tex: apêndices.
- tabela_*.tex e valores_*.tex: tabelas e números já calculados.
- figuras/: todas as imagens utilizadas, inclusive logotipos.
- codigos/: os arquivos completos lidos pelo apêndice de códigos.
- dados/: cópia das configurações e índice SHA-256 para consulta.

Este pacote é editorial: as figuras e tabelas estão prontas. Recompilar o
LaTeX NÃO executa novas simulações nem atualiza automaticamente os números.
O anexo usa reticências nas partes de apoio dos executores. Esses excertos
estão em codigos/relatorio/codigos_apendice/. Os arquivos originais completos
também estão em codigos/, com seus bytes e hashes preservados. Apenas os
caminhos de leitura do LaTeX foram ajustados para ficarem dentro do projeto.
As dependências e os dados necessários para reexecutar cálculos estão no
repositório completo, não neste pacote de edição:
https://github.com/MHC-CodeSmith/STF_MotorHome

Versão limpa, sem destaques amarelos e sem arquivos temporários de compilação.
Organização, conteúdo, fontes, atribuições, resultados e códigos preservados.
MANIFESTO_FONTES.json registra a origem e o SHA-256 de cada arquivo incluído.
'''
    files['LEIA_ME_OVERLEAF.txt'] = readme.encode()
    version = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    manifest = {'source_commit': version, 'main_document': 'main.tex',
                'compiler': 'pdfLaTeX', 'code_files': len(code_index),
                'yellow_highlights': False, 'files': sorted(mapping, key=lambda item: item['target'])}
    files['MANIFESTO_FONTES.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, content in sorted(files.items()):
            # Stable timestamp and permissions keep repeated exports reproducible.
            info = zipfile.ZipInfo(name, (2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    return {'zip': str(destination), 'files': len(files),
            'bytes': destination.stat().st_size,
            'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
            'source_commit': version, 'code_files': len(code_index)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destino', type=Path, default=REPORT / 'Aurora_Solar_Overleaf.zip')
    args = parser.parse_args()
    print(json.dumps(build(args.destino), ensure_ascii=False))


if __name__ == '__main__':
    main()
