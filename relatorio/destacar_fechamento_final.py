"""Destaca apenas o fechamento posterior ao relatório mesclado na PR14."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

import pymupdf as fitz

import destacar_revisao_pr13_pr14 as engine

BASE_COMMIT = '11e8bfc8f537f54966cfc4c06cf8792718e5b57d'
BASE_SHA256 = 'bb830b940c9940b97066a420bf12f70790d1bc19aafb1a4f086416c08049ae88'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', type=Path, required=True)
    args = parser.parse_args()
    report = Path(__file__).resolve().parent
    engine.BASE_COMMIT = BASE_COMMIT
    engine.BASE_SHA256 = BASE_SHA256
    with tempfile.TemporaryDirectory(prefix='aurora-yellow-') as directory:
        temporary = Path(directory) / 'destaques.pdf'
        receipt = Path(directory) / 'recibo.json'
        result = engine.create(args.original, report / 'relatorio.pdf', temporary, receipt)
        document = fitz.open(temporary)
        for page in document:
            for annotation in page.annots() or []:
                annotation.set_info(title='Fechamento posterior à PR14',
                                    content='Alteração comparada ao relatório da main11e8bfc; texto idêntico apenas deslocado não é marcado.')
                annotation.update()
        document.set_metadata({**document.metadata,
            'subject': 'Somente alterações posteriores à PR14, base main11e8bfc.'})
        output = report / 'Aurora_Solar_Revisado_Destaques_Amarelos.pdf'
        document.save(output, garbage=4, deflate=True)
    result['scope'] = 'Somente fechamento posterior à PR14, comparado à main11e8bfc'
    result['output_pdf_sha256'] = hashlib.sha256(output.read_bytes()).hexdigest()
    result['deletions'] = 'Consultar Aurora_Solar_Antes_e_Depois.pdf e o diff do fechamento final.'
    (report / 'dados_revisao/destaques_fechamento_final.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
