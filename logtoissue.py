"""Offline Compose help-request drafts. Requires Python 3.8+."""
import argparse
import codecs
import re
import sys
from pathlib import Path

LIMIT = 2 * 1024 * 1024
DEMO = ("error while interpolating services.api.environment: required variable "
        "DB_PASSWORD is missing a value: contact équipe@example.invalid")
ENGINE = re.compile(r"\b(cannot connect to the docker daemon|is the docker daemon running\?)", re.I)
PIPE = re.compile(r"open //\./pipe/(?:docker_engine|dockerDesktopLinuxEngine|dockerDesktopWindowsEngine): "
                  r"(?:the system cannot find the file specified|le fichier spécifié est introuvable)", re.I)
PORT = re.compile(r"\b(port is already allocated|address already in use|only one usage of each socket address)", re.I)
VARIABLE = re.compile(r"\brequired variable ([A-Za-z_][A-Za-z_0-9]{0,127}) "
                      r"(is missing a value|is not set|has no value)\b", re.I | re.ASCII)

COPY = {
    'fr': (
        ['Moteur Docker indisponible', 'Variable obligatoire manquante', 'Port déjà occupé', 'Cause inconnue'],
        ['Compose ne semble pas pouvoir joindre le moteur Docker.',
         'Compose ne trouve pas de valeur pour une variable obligatoire.',
         'Le port demandé semble déjà utilisé.',
         'Le journal ne permet pas de retenir une cause unique.'],
        ['Consulter la partie serveur de `docker version`.',
         'Vérifier dans le fichier Compose le nom de la variable et si une valeur vide est autorisée.',
         'Consulter les ports en écoute avec `netstat -ano` sous Windows.',
         'Relire la première erreur du journal local et son contexte.'],
        ['Extrait filtré', 'Cause probable', 'Prochaine vérification', 'Ce que j’ai essayé',
         'À compléter.', 'Aucun indice reconnu. Texte libre masqué.',
         'Relisez avant partage. Le filtrage ne garantit pas l’anonymat.']),
    'en': (
        ['Docker engine unavailable', 'Required variable missing', 'Port already in use', 'Unknown cause'],
        ['Compose appears unable to reach the Docker engine.',
         'Compose cannot find a value for a required variable.',
         'The requested port appears to be in use.',
         'The log does not establish a single cause.'],
        ['Inspect the server section of `docker version`.',
         'Check the variable name in the Compose file and whether an empty value is allowed.',
         'Inspect listening ports with `netstat -ano` on Windows.',
         'Review the first error and its context in the local log.'],
        ['Filtered excerpt', 'Probable cause', 'Next check', 'What I tried',
         'To complete.', 'No recognized clue. Free text withheld.',
         'Review before sharing. Filtering cannot guarantee anonymity.'])
}


def draft(log, lang):
    titles, causes, checks, labels = COPY[lang]
    clues = {}
    for line in log.splitlines():
        engine = ENGINE.search(line)
        if engine:
            clues.setdefault(0, engine[1].lower())
        elif PIPE.search(line.replace('\\', '/')):
            clues.setdefault(0, 'open //./pipe/[...]')
        variable = VARIABLE.search(line)
        if variable:
            clues.setdefault(1, 'required variable ' + variable[1] + ' ' + variable[2].lower())
        port = PORT.search(line)
        if port and re.search(r'\b(bind|listen|ports?)\b', line, re.I):
            clues.setdefault(2, port[1].lower())
    family = next(iter(clues)) if len(clues) == 1 else 3
    excerpt = '\n'.join(clues.values()) or labels[5]
    return (f'# Docker Compose — {titles[family]}\n\n'
            f'## {labels[0]}\n\n```text\n{excerpt}\n```\n\n'
            f'## {labels[1]}\n\n{causes[family]}\n\n'
            f'## {labels[2]}\n\n{checks[family]}\n\n'
            f'## {labels[3]}\n\n{labels[4]}\n\n> {labels[6]}\n')


def decode(data, encoding):
    if encoding != 'auto':
        return data.decode(encoding)
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return data.decode('utf-16')
    try:
        return data.decode('utf-8-sig')
    except UnicodeDecodeError:
        return data.decode('cp1252')


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, 'Arguments invalides / Invalid arguments. See --help.\n')


def main():
    parser = Parser(prog='logtoissue', description='Docker Compose → Markdown')
    parser.add_argument('file', nargs='?', help='local log (default: stdin)')
    parser.add_argument('--lang', choices=['fr', 'en'], default='fr')
    parser.add_argument('--encoding', choices=['auto', 'utf-8-sig', 'utf-16', 'cp1252', 'cp850'], default='auto')
    parser.add_argument('--output', metavar='FILE', help='create a new UTF-8 Markdown file')
    parser.add_argument('--demo', action='store_true', help='show both languages with synthetic input')
    args = parser.parse_args()
    try:
        if args.demo:
            if args.file:
                parser.error('demo with file')
            result = ('Avant / Before (synthetic)\n' + DEMO.replace('équipe@example.invalid', '[…]') +
                      '\n\nAprès / After\n\n' + draft(DEMO, 'fr') + '\n' + draft(DEMO, 'en'))
        else:
            if args.file:
                with Path(args.file).open('rb') as stream:
                    data = stream.read(LIMIT + 1)
            else:
                data = sys.stdin.buffer.read(LIMIT + 1)
            if len(data) > LIMIT:
                parser.exit(2, 'Limite / Limit: 2 MiB.\n')
            result = draft(decode(data, args.encoding), args.lang)
        if args.output:
            with open(args.output, 'x', encoding='utf-8', newline='\n') as stream:
                stream.write(result)
        else:
            sys.stdout.reconfigure(errors='backslashreplace')
            sys.stdout.write(result)
            sys.stdout.flush()
    except (OSError, UnicodeError, ValueError):
        parser.exit(2, 'Lecture, encodage ou écriture impossible / Read, encoding or write failed.\n')


if __name__ == '__main__':
    main()
