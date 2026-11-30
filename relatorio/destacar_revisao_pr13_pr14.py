"""Marca somente o conteúdo alterado no PR14, usando o PDF após o PR13.

Não acumula destaques anteriores. Ignora cabeçalhos, rodapés e sumário; reúne
palavras hifenizadas pela diagramação e não pinta trechos apenas deslocados.
O PDF sem marcações não é modificado. Exclusões ficam no quadro antes/depois.
"""
import argparse
from collections import defaultdict
import difflib
import hashlib
import json
from pathlib import Path
import re
import unicodedata

import pymupdf as fitz

BASE_COMMIT = '6bdea39a25506bb0ca6d8b0505f3f92d92b28a62'
BASE_SHA256 = '286a664db3671de930ebacbbdd56e128a0b6f2b9635c6e492788178ab68f526e'


def content_words(doc):
    introduction = next(page - 1 for level, title, page in doc.get_toc()
                        if level == 1 and title == 'Introdução')
    result = []
    for page_index in range(introduction, len(doc)):
        page = doc[page_index]
        raw = [w for w in page.get_text('words', sort=True)
               if w[1] >= 48 and w[3] <= page.rect.height - 40]
        for word in raw:
            token = unicodedata.normalize('NFKC', word[4]).replace('\u00ad', '').casefold()
            location = (page_index, word)
            # Only join an alphabetic word split at a physical line ending.
            if (result and re.fullmatch(r'[^\W\d_]+-', result[-1][0])
                    and token[:1].isalpha()
                    and result[-1][1][-1][0] == page_index
                    and result[-1][1][-1][1][5:7] != word[5:7]):
                result[-1] = (result[-1][0][:-1] + token, result[-1][1] + [location])
            else:
                result.append((token, [location]))
    return result


def changed_tokens(old_tokens, new_tokens):
    matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens, autojunk=False)
    changed = set()
    for tag, _, _, start, end in matcher.get_opcodes():
        if tag in ('insert', 'replace'):
            changed.update(range(start, end))
    initial_count = len(changed)
    # A verbatim sequence present anywhere in the baseline is not new prose.
    # Eight-word shingles cover unchanged blocks moved to the appendix, while
    # the ordered diff above still detects short edits within a paragraph.
    width = 8
    known = {tuple(old_tokens[i:i + width])
             for i in range(len(old_tokens) - width + 1)}
    unchanged = set()
    for i in range(len(new_tokens) - width + 1):
        if tuple(new_tokens[i:i + width]) in known:
            unchanged.update(range(i, i + width))
    changed.difference_update(unchanged)
    return changed, initial_count


def create(original, revised, output, receipt):
    assert hashlib.sha256(original.read_bytes()).hexdigest() == BASE_SHA256, \
        'O PDF-base precisa ser exatamente o publicado após o merge do PR13.'
    old = fitz.open(original)
    new = fitz.open(revised)
    # Always start from the clean report, never from a highlighted derivative.
    assert not any(list(page.annots() or []) for page in new), \
        'Use o PDF limpo para evitar acumular marcações de rodadas anteriores.'
    old_words, new_words = content_words(old), content_words(new)
    changed, initial_count = changed_tokens(
        [word[0] for word in old_words], [word[0] for word in new_words])
    blocks = defaultdict(list)
    for index in sorted(changed):
        for page_index, word in new_words[index][1]:
            blocks[page_index, word[5]].append(fitz.Rect(word[:4]))
    for (page_index, _), rects in blocks.items():
        page = new[page_index]
        annot = page.add_highlight_annot(rects)
        annot.set_colors(stroke=(1, 1, 0))
        annot.set_opacity(.38)
        annot.set_info(title='Somente PR13 → PR14',
                       content='Conteúdo novo ou substituído no PR14, comparado ao PDF limpo após o PR13 (6bdea39).')
        annot.update()
    old_images = {hashlib.sha256(old.extract_image(x[0])['image']).hexdigest()
                  for page in old for x in page.get_images()}
    frames = 0
    for page in new:
        for image in page.get_images():
            if hashlib.sha256(new.extract_image(image[0])['image']).hexdigest() in old_images:
                continue
            for rect in page.get_image_rects(image[0]):
                annot = page.add_rect_annot(rect + (-2, -2, 2, 2))
                annot.set_colors(stroke=(1, .8, 0))
                annot.set_border(width=2)
                annot.set_info(title='Figura alterada no PR14',
                               content='Imagem nova ou regenerada nesta rodada, comparada ao PDF após o PR13.')
                annot.update()
                frames += 1
    new.set_metadata({**new.metadata,
                      'subject': 'Somente alterações PR13 → PR14. Base: merge 6bdea39; sem destaques históricos. Sumário, paginação e texto apenas deslocado não são marcados.'})
    output.parent.mkdir(parents=True, exist_ok=True)
    new.save(output, garbage=4, deflate=True)
    result = {
        'scope': 'Somente alterações do relatório entre PR13 e PR14',
        'base_commit': BASE_COMMIT,
        'base_pdf_sha256': BASE_SHA256,
        'revised_pdf_sha256': hashlib.sha256(revised.read_bytes()).hexdigest(),
        'output_pdf_sha256': hashlib.sha256(output.read_bytes()).hexdigest(),
        'pages': len(new),
        'comparison_tokens_before_moved_text_filter': initial_count,
        'highlighted_tokens': len(changed),
        'highlight_annotations': len(blocks),
        'changed_figure_frames': frames,
        'historical_annotations_retained': 0,
        'front_matter_highlighted': False,
        'unchanged_moved_text_highlighted': False,
        'method': 'Ordered word diff; line-wrap dehyphenation; exclusion of unchanged sequences of at least eight words anywhere in the baseline. Not a semantic or source-code diff.',
        'deletions': 'Consultar Aurora_Solar_Antes_e_Depois.pdf e o diff do PR14.',
    }
    receipt.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', type=Path, required=True)
    parser.add_argument('--revisado', type=Path, default=Path('relatorio/relatorio.pdf'))
    parser.add_argument('--destino', type=Path,
                        default=Path('relatorio/Aurora_Solar_Revisado_Destaques_Amarelos.pdf'))
    parser.add_argument('--recibo', type=Path,
                        default=Path('relatorio/dados_revisao/destaques_pr13_pr14.json'))
    args = parser.parse_args()
    print(json.dumps(create(args.original, args.revisado, args.destino, args.recibo),
                     ensure_ascii=False))


if __name__ == '__main__':
    main()
