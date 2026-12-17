#!/usr/bin/env python3
"""Write usr/share/edukasaun-desktop/i18n/<lang>.json from catalog_full.py
(Portuguese, Indonesian, Tetun) and catalog_core.py (Malay, Filipino, Thai,
Vietnamese, Chinese). Brazilian Portuguese is pt.json plus pt_BR.json with
only the words that differ.

    python3 tools/i18n/build-catalogs.py
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catalog_full import FULL
from catalog_core import CORE, LANGS
from catalog_0920 import NEW
from catalog_0921 import NEW_0921
from catalog_0922 import NEW_0922
from catalog_0923 import NEW_0923
from catalog_0924 import NEW_0924
from catalog_0925 import NEW_0925
from catalog_0100 import NEW_0100
from catalog_0101 import NEW_0101
from catalog_0102 import NEW_0102
from catalog_0110 import NEW_0110
from catalog_0111 import NEW_0111
from catalog_0112 import RC3_ROWS
from catalog_0113 import PRESTABLE_ROWS
from catalog_1128 import ROWS_1128
from catalog_1129 import ROWS_1129
from catalog_1130 import ROWS_1130
from catalog_121 import ROWS_121
from catalog_122 import ROWS_122
from catalog_123 import ROWS_123
from catalog_127 import ROWS_127
from catalog_128 import ROWS_128
from catalog_1210 import ROWS_1210
from catalog_1220 import ROWS_1220
from fix_tetun import TETUN_FIX, TETUN_WORDS

OUT = HERE.parents[1]/'usr'/'share'/'edukasaun-desktop'/'i18n'

# European -> Brazilian Portuguese, whole words only.
PT_BR = [
    ('Ecrã', 'Tela'), ('ecrã', 'tela'), ('Definições', 'Configurações'), ('definições', 'configurações'),
    ('Predefinições', 'Configurações padrão'), ('predefinição', 'padrão'), ('Predefinição', 'Padrão'),
    ('ficheiros', 'arquivos'), ('ficheiro', 'arquivo'), ('Ficheiros', 'Arquivos'), ('Ficheiro', 'Arquivo'),
    ('Utilizador', 'Usuário'), ('utilizador', 'usuário'), ('Utilizadores', 'Usuários'), ('utilizadores', 'usuários'),
    ('Guardar', 'Salvar'), ('guardar', 'salvar'), ('guardadas', 'salvas'), ('guardada', 'salva'),
    ('guardados', 'salvos'), ('guardado', 'salvo'), ('Guardado', 'Salvo'), ('Guarde', 'Salve'),
    ('Prima', 'Pressione'), ('prima', 'pressione'), ('Terminar sessão', 'Sair'),
    ('Terminar a sessão do', 'Sair do'), ('palavra-passe', 'senha'), ('Palavra-passe', 'Senha'),
    ('controlo', 'controle'), ('A salvar', 'Salvando'), ('a salvar', 'salvando'),
    ('Transferir', 'Baixar'), ('rato', 'mouse'), ('Rato', 'Mouse'), ('ecrãs', 'telas'), ('Ecrãs', 'Telas'),
    ('gestor', 'gerenciador'), ('Gestor', 'Gerenciador'), ('a reiniciar', 'reiniciando'),
    ('a ser reconstruída', 'sendo reconstruída'), ('Repor', 'Redefinir'), ('repostas', 'restauradas'),
    ('Aceder', 'Acessar'), ('aceder', 'acessar'), ('Ativar', 'Ativar'), ('equipa', 'equipe'),
]

# 'Ecrã' is masculine, 'tela' feminine.
PT_BR_AFTER = [
    ('o tela', 'a tela'), ('O tela', 'A tela'), ('do tela', 'da tela'), ('neste tela', 'nesta tela'),
    ('Novo tela', 'Nova tela'), ('novo tela', 'nova tela'), ('tela inteiro', 'tela inteira'),
    ('tela de entrada atualizado', 'tela de entrada atualizada'), ('Tela de entrada atualizado', 'Tela de entrada atualizada'),
    ('só pode ser alterado', 'só pode ser alterada'), ('Redefinir predefinições', 'Restaurar padrões'),
    ('Tela de entrada não alterado', 'Tela de entrada não alterada'),
    # 0.11: 'ecrã tátil' -> 'tela tátil' (feminine), Brazilian spelling.
    ('Nenhum tela tátil encontrado', 'Nenhuma tela tátil encontrada'), ('um tela tátil', 'uma tela tátil'),
    ('os telas táteis', 'as telas táteis'), ('Tela tátil ligado', 'Tela tátil ligada'),
    ('a tela integrado', 'a tela integrada'), ('Um tela rodado é seguido automaticamente', 'Uma tela girada é seguida automaticamente'),
    ('um tela montado rodado', 'uma tela montada girada'), ('logótipo', 'logotipo'), ('partilham', 'compartilham'),
    # 0.11 Pre-Stable.
    ('Todos os telas', 'Todas as telas'), ('todos os telas', 'todas as telas'), ('os telas', 'as telas'),
    ('num só tela', 'numa só tela'), ('este tela', 'esta tela'), ('um tela de entrada', 'uma tela de entrada'),
]
# 'ligado' is 'connected' only for networks; elsewhere it means 'on'.
PT_BR_NET = [('desligado', 'desconectado'), ('Desligado', 'Desconectado'), ('ligado', 'conectado'),
             ('Ligado', 'Conectado'), ('ligada', 'conectada'), ('Ligada', 'Conectada')]

def _words(text, pairs):
    for a, b in pairs:
        text = re.sub(r'(?<![\w-])'+re.escape(a)+r'(?![\w-])', b, text)
    return text

def br(text, en=''):
    text = _words(text, PT_BR)
    if re.search(r'onnect|Offline|Wi-Fi|Ethernet', en):
        text = _words(text, PT_BR_NET)
    for a, b in PT_BR_AFTER:
        text = text.replace(a, b)
    return text

def write(name, data):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT/f'{name}.json'
    path.write_text(json.dumps(dict(sorted(data.items())), ensure_ascii=False, indent=1)+'\n', encoding='utf-8')
    print(f'{path.relative_to(HERE.parents[1])}: {len(data)} texts')

def rename(text):
    """1.2.7: Eduka-Notch is now Eduka-Norra (the older catalogs keep the old
    name; the texts of the programs use the new one). A text that names
    Eduka-Norra already ("Eduka-Notch is now Eduka-Norra") stays as it is."""
    text = str(text)
    return text if 'Eduka-Norra' in text else text.replace('Eduka-Notch', 'Eduka-Norra')

def check(lang, key, value):
    want = set(re.findall(r'\{\w+\}', key))
    if set(re.findall(r'\{\w+\}', value)) != want:
        raise SystemExit(f'{lang}: placeholders differ in {key!r} -> {value!r}')

def main():
    cats = {'pt': {}, 'id': {}, 'tet': {}, 'pt_BR': {}}
    seen = set()
    prior = FULL + NEW + NEW_0921 + NEW_0922 + NEW_0923 + NEW_0924 + NEW_0925 + NEW_0100 + NEW_0101 + NEW_0102 + NEW_0110 + NEW_0111
    # 0.11 RC3: a text an older catalog has already keeps that translation.
    have = {r[0] for r in prior}
    new_0112 = [r for r in RC3_ROWS if r[0] not in have]
    # 0.11 Pre-Stable: the same for its texts.
    have |= {r[0] for r in new_0112}
    new_0113 = [r for r in PRESTABLE_ROWS if r[0] not in have]
    # Edukasaun Desktop Suite 1.1.28: the same for its texts.
    have |= {r[0] for r in new_0113}
    new_1128 = [r for r in ROWS_1128 if r[0] not in have]
    # Edukasaun Desktop Suite 1.1.29: the same for its texts.
    have |= {r[0] for r in new_1128}
    new_1129 = [r for r in ROWS_1129 if r[0] not in have]
    # Edukasaun Desktop Suite 1.1.30: the same for its texts.
    have |= {r[0] for r in new_1129}
    new_1130 = [r for r in ROWS_1130 if r[0] not in have]
    # Edukasaun Desktop Suite 1.2.1: the same for its texts.
    have |= {r[0] for r in new_1130}
    new_121 = [r for r in ROWS_121 if r[0] not in have]
    # Edukasaun Desktop Suite 1.2.2: the same for its texts.
    have |= {r[0] for r in new_121}
    new_122 = [r for r in ROWS_122 if r[0] not in have]
    # Edukasaun Desktop Suite 1.2.3: the same for its texts.
    have |= {r[0] for r in new_122}
    new_123 = [r for r in ROWS_123 if r[0] not in have]
    # Edukasaun Desktop Suite 1.2.7: the same for its texts (compared after
    # the rename: an older "Eduka-Notch" text counts as the "Eduka-Norra" one).
    have |= {r[0] for r in new_123}
    renamed = {rename(k) for k in have}
    new_127 = [r for r in ROWS_127 if r[0] not in have and rename(r[0]) not in renamed]
    # Edukasaun Desktop Suite 1.2.8: the same for its texts.
    have |= {r[0] for r in new_127}
    renamed = {rename(k) for k in have}
    new_128 = [r for r in ROWS_128 if r[0] not in have and rename(r[0]) not in renamed]
    # Edukasaun Desktop Suite 1.2.10: the same for its texts.
    have |= {r[0] for r in new_128}
    renamed = {rename(k) for k in have}
    new_1210 = [r for r in ROWS_1210 if r[0] not in have and rename(r[0]) not in renamed]
    # Edukasaun Desktop Suite 1.2.20: the same for its texts.
    have |= {r[0] for r in new_1210}
    renamed = {rename(k) for k in have}
    new_1220 = [r for r in ROWS_1220 if r[0] not in have and rename(r[0]) not in renamed]
    for row in (prior + new_0112 + new_0113 + new_1128 + new_1129 + new_1130 + new_121 + new_122 + new_123 + new_127
                + new_128 + new_1210 + new_1220):
        # 1.2.7: Eduka-Notch is called Eduka-Norra (in every language).
        en, pt, idn, tet = (rename(x) for x in row)
        tet = TETUN_FIX.get(en, tet)
        for a, b in TETUN_WORDS:
            tet = tet.replace(a, b)
        if en in seen:
            raise SystemExit(f'duplicate: {en!r}')
        seen.add(en)
        for lang, value in (('pt', pt), ('id', idn), ('tet', tet)):
            check(lang, en, value)
            if value != en: cats[lang][en] = value
        b = br(pt, en)
        if b != pt: cats['pt_BR'][en] = b
    for lang in LANGS: cats[lang] = {}
    seen = set()
    for row in CORE:
        row = tuple(rename(x) for x in row)
        en, values = row[0], row[1:]
        if len(values) != len(LANGS): raise SystemExit(f'wrong column count: {en!r}')
        if en in seen: raise SystemExit(f'duplicate: {en!r}')
        seen.add(en)
        for lang, value in zip(LANGS, values):
            check(lang, en, value)
            if value != en: cats[lang][en] = value
    for name, data in cats.items():
        write(name, data)

if __name__ == '__main__':
    main()
