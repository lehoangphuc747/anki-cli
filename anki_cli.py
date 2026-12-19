#!/usr/bin/env python3
"""Anki CLI — made by ankivn.com

Command line for Anki through the "Your Anki Connector" add-on (port 8484, then 8766).
Python 3.8+, standard library only.

Env:   ANKIVN_URL=http://host:port  force one address   ANKIVN_TIMEOUT=seconds (default 300)
Exit:  0 ok · 1 Anki/add-on returned an error · 2 bad usage · 3 cannot reach Anki · 130 interrupted
"""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request

NAME, VERSION, CREDIT = 'Anki CLI', '0.3.0', 'made by ankivn.com'
DEFAULT_URLS = ['http://127.0.0.1:8484', 'http://127.0.0.1:8766']


class CliError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg)
        self.code = code


def call(action, params=None, url=None, timeout=None):
    """POST one AnkiConnect-style request; try each address until one answers."""
    urls = [url] if url else [os.environ['ANKIVN_URL']] if os.environ.get('ANKIVN_URL') else DEFAULT_URLS
    timeout = timeout or float(os.environ.get('ANKIVN_TIMEOUT') or 300)
    body = json.dumps({'action': action, 'version': 6, 'params': params or {}}).encode()
    last = None
    for u in urls:
        try:
            req = urllib.request.Request(u, body, {'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.load(r)
        except (urllib.error.URLError, OSError, ValueError) as e:
            last = e
            continue
        if out.get('error'):
            raise CliError(out['error'], 1)
        return out['result']
    raise CliError('cannot reach Anki at %s (%s). Open Anki with the Your Anki Connector add-on.' % (', '.join(urls), last), 3)


def api(a, action, params=None):
    return call(action, params, a.url, a.timeout)


def emit(a, data, text=None):
    """--json prints the raw result; otherwise `text(data)` prints the human form."""
    if a.json or text is None:
        print(json.dumps(data, ensure_ascii=False, indent=None if a.json else 2))
    else:
        text(data)


def log(a, msg):
    if not a.quiet:
        print(msg, file=sys.stderr)


def cmd_status(a):
    p, info, decks = api(a, 'ankivnProfiles'), api(a, 'ankivnStudyInfo'), api(a, 'ankivnDeckList')
    top = [d for d in decks if '::' not in d['name']]
    due = {k: sum(d[k] for d in top) for k in 'nlr'}
    data = {'profile': p['active'], 'profileOpen': p['profileOpen'], 'cards': p['cards'], 'due': due, 'unsynced': bool(info.get('unsynced'))}

    def text(d):
        print('%s — %s' % (NAME, CREDIT))
        print('profile : %s%s' % (d['profile'], '' if d['profileOpen'] else '  (none open)'))
        print('cards   : %s' % d['cards'])
        print('due now : new %(n)d · learning %(l)d · review %(r)d' % d['due'])
        print('unsynced: %s' % ('yes' if d['unsynced'] else 'no'))
    emit(a, data, text)


def cmd_decks(a):
    rows = [d for d in api(a, 'ankivnDeckList')
            if (not a.due or d['n'] or d['l'] or d['r']) and (a.depth is None or d['name'].count('::') <= a.depth)]

    def text(rows):
        for d in rows:
            depth = d['name'].count('::')
            print('%s%-*s  new %-4d lrn %-4d rev %-4d' % ('  ' * depth, max(1, 48 - 2 * depth), d['name'].split('::')[-1], d['n'], d['l'], d['r']))
    emit(a, rows, text)


def cmd_profiles(a):
    p = api(a, 'ankivnProfiles')

    def text(p):
        for n in p['profiles']:
            print('%s %s' % ('*' if n == p['active'] else ' ', n))
    emit(a, p, text)


def cmd_switch(a):
    emit(a, api(a, 'ankivnSwitchProfile', {'name': a.name}))
    log(a, 'Takes a few seconds; check with: anki profiles')


def cmd_rename(a):
    emit(a, api(a, 'ankivnRenameProfile', {'name': a.old, 'newName': a.new}))


def cmd_actions(a):
    acts = api(a, 'ankivnActions')
    acts = acts.get('actions', acts)
    acts = {n: v for n, v in sorted(acts.items()) if a.filter.lower() in n.lower()}

    def text(acts):
        for n, v in acts.items():
            print('%s%-28s %s' % ('✎ ' if v.get('writes') else '  ', n, v.get('summary', '')))
    emit(a, acts, text)


def cmd_call(a):
    raw = sys.stdin.read() if a.json_params == '-' else a.json_params
    try:
        params = json.loads(raw) if raw else {}
    except ValueError as e:
        raise CliError('params is not valid JSON: %s' % e, 2)
    emit(a, api(a, a.action, params))


def cmd_dialogs(a):
    def text(ds):
        if not ds:
            print('no dialog is open')
        for w in ds:
            print('[%s] %s  (%s%s)' % (w['id'], w['title'] or '(untitled)', w['class'], ', modal' if w['modal'] else ''))
            for t in w['text']:
                print('  "%s"' % t)
            for c in w['controls']:
                extra = (' [%s]' % ('x' if c['checked'] else ' ')) if 'checked' in c else ''
                print('  %2d  %-8s %s%s' % (c['id'], c['kind'], c['text'], extra))
    emit(a, api(a, 'ankivnDialogs'), text)


def cmd_act(a):
    p = {'action': a.cmd_name, 'control': int(a.control) if a.control.isdigit() else a.control}
    if a.value is not None:
        p['value'] = a.value
    if a.dialog:
        p['dialog'] = a.dialog
    emit(a, api(a, 'ankivnDialogAct', p))


def cmd_close(a):
    emit(a, api(a, 'ankivnDialogAct', {'action': 'close', **({'dialog': a.dialog} if a.dialog else {})}))


def cmd_shot(a):
    r = api(a, 'ankivnDialogShot', {'dialog': a.dialog} if a.dialog else {})
    with open(a.out, 'wb') as f:
        f.write(base64.b64decode(r['png']))
    emit(a, {'dialog': r['dialog'], 'width': r['width'], 'height': r['height'], 'file': a.out},
         lambda d: print('%s  %dx%d  -> %s' % (d['dialog'], d['width'], d['height'], d['file'])))


def cmd_import(a):
    try:
        reviews = json.load(sys.stdin if a.file == '-' else open(a.file, encoding='utf-8'))
    except (OSError, ValueError) as e:
        raise CliError('cannot read %s: %s' % (a.file, e), 2)
    if isinstance(reviews, dict):
        reviews = reviews.get('reviews', [])
    r = api(a, 'ankivnImportReviews', {'reviews': reviews, 'dryRun': not a.write})

    def text(r):
        print('%s: imported %d, skipped %d, errors %d, cards %d' % ('WRITTEN' if a.write else 'dry run (nothing written)', r['imported'], r['skipped'], len(r['errors']), len(r['perCard'])))
        for e in r['errors']:
            print('  error', e)
        if not a.write:
            print('add --write to apply (one undo step in Anki)')
    emit(a, r, text)
    if r['errors']:
        raise CliError('%d review(s) had errors' % len(r['errors']), 1)


COMPLETION = {
    'bash': '_anki() { local c; c=$(anki completion --words "${COMP_WORDS[@]:1:COMP_CWORD-1}" 2>/dev/null); COMPREPLY=($(compgen -W "$c" -- "${COMP_WORDS[COMP_CWORD]}")); }\ncomplete -F _anki anki',
    'zsh': '_anki() { reply=(${(f)"$(anki completion --words ${words[2,CURRENT-1]} 2>/dev/null | tr " " "\\n")"}); }\ncompctl -K _anki anki',
    'powershell': 'Register-ArgumentCompleter -Native -CommandName anki -ScriptBlock { param($w, $ast) $t = @($ast.CommandElements | Select-Object -Skip 1 | ForEach-Object { $_.ToString() }); if ($t.Count -gt 0 -and $t[-1] -eq $w) { $t = $t[0..($t.Count-2)] }; (anki completion --words @t) -split " " | Where-Object { $_ -like "$w*" } | ForEach-Object { [System.Management.Automation.CompletionResult]::new($_, $_, "ParameterValue", $_) } }',
    'fish': 'complete -c anki -f -a "(anki completion --words (commandline -opc)[2..-1] | string split \' \')"',
}


def cmd_completion(a):
    if a.words is not None:  # internal: words typed so far -> candidates
        sub = a.parser._subparsers._group_actions[0].choices
        done = [w for w in a.words if not w.startswith('-')]
        p = sub.get(done[0]) if done else None
        flags = [o for act in p._actions for o in act.option_strings] if p else []
        print(' '.join(flags if p else list(sub)))
    elif a.shell:
        print(COMPLETION[a.shell])
    else:
        raise CliError('usage: anki completion bash|zsh|fish|powershell   (e.g. eval "$(anki completion bash)")', 2)


def build():
    common = argparse.ArgumentParser(add_help=False)
    g = common.add_argument_group('global options')
    g.add_argument('--json', action='store_true', default=argparse.SUPPRESS, help='print raw JSON (for scripts and AI agents)')
    g.add_argument('--url', default=argparse.SUPPRESS, help='Anki address, e.g. http://127.0.0.1:8766 (env ANKIVN_URL)')
    g.add_argument('--timeout', type=float, default=argparse.SUPPRESS, help='seconds to wait for Anki (default 300, env ANKIVN_TIMEOUT)')
    g.add_argument('-q', '--quiet', action='store_true', default=argparse.SUPPRESS, help='no hints on stderr')

    ap = argparse.ArgumentParser(prog='anki', parents=[common], description='%s — %s' % (NAME, CREDIT), epilog=CREDIT + '. Exit codes: 0 ok, 1 Anki error, 2 usage, 3 Anki unreachable.')
    ap.add_argument('--version', action='version', version='%s %s — %s' % (NAME, VERSION, CREDIT))
    sub = ap.add_subparsers(dest='cmd', metavar='command')

    def add(name, f, help, **kw):
        p = sub.add_parser(name, parents=[common], help=help, description=help, **kw)
        p.set_defaults(f=f)
        return p

    add('status', cmd_status, 'profile, card count, due now')
    d = add('decks', cmd_decks, 'deck tree with new/learning/review counts')
    d.add_argument('--due', action='store_true', help='only decks with something due')
    d.add_argument('--depth', type=int, help='deepest level to show (0 = top)')
    add('profiles', cmd_profiles, 'list profiles (* = open)')
    add('switch', cmd_switch, 'switch profile (no sync)').add_argument('name')
    r = add('rename-profile', cmd_rename, 'rename a profile (no sync)')
    r.add_argument('old')
    r.add_argument('new')
    add('actions', cmd_actions, 'list add-on actions (✎ = writes)').add_argument('filter', nargs='?', default='')
    c = add('call', cmd_call, 'call any action: anki call ankivnDeckList \'{"x":1}\'  (params "-" = read stdin)')
    c.add_argument('action')
    c.add_argument('json_params', nargs='?', metavar='params', help='JSON object, or - for stdin')
    i = add('import-reviews', cmd_import, 'record reviews from a JSON file or - (dry run unless --write)')
    i.add_argument('file')
    i.add_argument('--write', action='store_true', help='really write (one undo step in Anki)')
    add('dialogs', cmd_dialogs, "list Anki's open dialogs with numbered controls")
    for name, hlp in (('click', 'press a button (by number or text)'), ('check', 'tick a checkbox or list item'),
                      ('uncheck', 'untick a checkbox or list item'), ('select', 'select a list item'), ('set', 'set an input, text box or choice')):
        k = add(name, cmd_act, hlp)
        k.add_argument('control', help='number from `anki dialogs`, or its text')
        if name == 'set':
            k.add_argument('value')
        k.add_argument('--dialog', help='dialog id (default: the one in front)')
        k.set_defaults(cmd_name=name, **({} if name == 'set' else {'value': None}))
    k = add('close-dialog', cmd_close, 'close the dialog in front')
    k.add_argument('--dialog')
    k = add('shot', cmd_shot, 'save a PNG of a dialog (or --dialog main)')
    k.add_argument('out', nargs='?', default='anki-dialog.png')
    k.add_argument('--dialog')
    k = add('completion', cmd_completion, 'print a shell completion script: eval "$(anki completion bash)"')
    k.add_argument('shell', nargs='?', choices=sorted(COMPLETION))
    k.add_argument('--words', nargs='*', help=argparse.SUPPRESS)
    k.set_defaults(parser=ap)
    return ap


def main(argv=None):
    for st in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252/cp936...: never crash on Vietnamese, ✎, ·
        if hasattr(st, 'reconfigure'):
            st.reconfigure(encoding='utf-8', errors='replace')
    ap = build()
    a = ap.parse_args(argv)
    for k, v in dict(json=False, url=None, timeout=None, quiet=False).items():  # global flags may come before or after the command
        if not hasattr(a, k):
            setattr(a, k, v)
    if not a.cmd:
        print('%s — %s\n' % (NAME, CREDIT))
        ap.print_help()
        return 0
    try:
        a.f(a)
        sys.stdout.flush()
    except CliError as e:
        print('anki: error: %s' % e, file=sys.stderr)
        return e.code
    except KeyboardInterrupt:
        return 130
    except BrokenPipeError:
        os._exit(0)  # `anki ... | head`: stdout closed, not an error
    return 0


if __name__ == '__main__':
    sys.exit(main())
