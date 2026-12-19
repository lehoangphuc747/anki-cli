#!/usr/bin/env python3
"""Anki CLI — made by ankivn.com

Command line for Anki through the "Your Anki Connector" add-on (port 8484, then 8766).
Python 3.8+, standard library only.   Env: ANKIVN_URL to force one address.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

NAME, VERSION, CREDIT = 'Anki CLI', '0.2.0', 'made by ankivn.com'
URLS = [os.environ['ANKIVN_URL']] if os.environ.get('ANKIVN_URL') else ['http://127.0.0.1:8484', 'http://127.0.0.1:8766']


def call(action, params=None):
    body = json.dumps({'action': action, 'version': 6, 'params': params or {}}).encode()
    last = None
    for url in URLS:
        try:
            req = urllib.request.Request(url, body, {'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=300) as r:
                out = json.load(r)
        except (urllib.error.URLError, OSError) as e:
            last = e
            continue
        if out.get('error'):
            sys.exit('error: %s' % out['error'])
        return out['result']
    sys.exit('cannot reach Anki (%s). Open Anki with the Your Anki Connector add-on.' % last)


def show(x):
    print(json.dumps(x, ensure_ascii=False, indent=2))


def cmd_status(a):
    info, p = call('ankivnStudyInfo'), call('ankivnProfiles')
    print('%s — %s' % (NAME, CREDIT))
    print('profile : %s%s' % (p['active'], '' if p['profileOpen'] else '  (none open)'))
    print('cards   : %s' % p['cards'])
    decks = call('ankivnDeckList')
    top = [d for d in decks if '::' not in d['name']]
    print('due now : new %d · learning %d · review %d' % tuple(sum(d[k] for d in top) for k in 'nlr'))
    print('unsynced: %s' % ('yes' if info.get('unsynced') else 'no'))


def cmd_decks(a):
    for d in call('ankivnDeckList'):
        if a.due and not (d['n'] or d['l'] or d['r']):
            continue
        depth = d['name'].count('::')
        if a.depth is not None and depth > a.depth:
            continue
        print('%s%-*s  new %-4d lrn %-4d rev %-4d' % ('  ' * depth, max(1, 48 - 2 * depth), d['name'].split('::')[-1], d['n'], d['l'], d['r']))


def cmd_profiles(a):
    p = call('ankivnProfiles')
    for n in p['profiles']:
        print('%s %s' % ('*' if n == p['active'] else ' ', n))


def cmd_switch(a):
    show(call('ankivnSwitchProfile', {'name': a.name}))
    print('Takes a few seconds; check with: anki profiles', file=sys.stderr)


def cmd_rename(a):
    show(call('ankivnRenameProfile', {'name': a.old, 'newName': a.new}))


def cmd_actions(a):
    acts = call('ankivnActions')
    acts = acts.get('actions', acts)
    for n, v in sorted(acts.items()):
        if a.filter.lower() in n.lower():
            print('%s%-28s %s' % ('✎ ' if v.get('writes') else '  ', n, v.get('summary', '')))


def cmd_call(a):
    show(call(a.action, json.loads(a.json) if a.json else {}))


def cmd_dialogs(a):
    ds = call('ankivnDialogs')
    if not ds:
        print('no dialog is open')
    for w in ds:
        print('[%s] %s  (%s%s)' % (w['id'], w['title'] or '(untitled)', w['class'], ', modal' if w['modal'] else ''))
        for t in w['text']:
            print('  "%s"' % t)
        for c in w['controls']:
            extra = (' [%s]' % ('x' if c['checked'] else ' ')) if 'checked' in c else ''
            print('  %2d  %-8s %s%s' % (c['id'], c['kind'], c['text'], extra))


def cmd_act(a):
    p = {'action': a.cmd_name, 'control': int(a.control) if a.control.isdigit() else a.control}
    if a.value is not None:
        p['value'] = a.value
    if a.dialog:
        p['dialog'] = a.dialog
    show(call('ankivnDialogAct', p))


def cmd_close(a):
    show(call('ankivnDialogAct', {'action': 'close', **({'dialog': a.dialog} if a.dialog else {})}))


def cmd_shot(a):
    import base64
    r = call('ankivnDialogShot', {'dialog': a.dialog} if a.dialog else {})
    with open(a.out, 'wb') as f:
        f.write(base64.b64decode(r['png']))
    print('%s  %dx%d  -> %s' % (r['dialog'], r['width'], r['height'], a.out))


def cmd_import(a):
    with open(a.file, encoding='utf-8') as f:
        reviews = json.load(f)
    if isinstance(reviews, dict):
        reviews = reviews.get('reviews', [])
    r = call('ankivnImportReviews', {'reviews': reviews, 'dryRun': not a.write})
    print('%s: imported %d, skipped %d, errors %d, cards %d' % ('WRITTEN' if a.write else 'dry run (nothing written)', r['imported'], r['skipped'], len(r['errors']), len(r['perCard'])))
    for e in r['errors']:
        print('  error', e)
    if not a.write:
        print('add --write to apply (one undo step in Anki)')


def main():
    ap = argparse.ArgumentParser(prog='anki', description='%s — %s' % (NAME, CREDIT), epilog=CREDIT)
    ap.add_argument('--version', action='version', version='%s %s — %s' % (NAME, VERSION, CREDIT))
    sub = ap.add_subparsers(dest='cmd', metavar='command')
    sub.add_parser('status', help='profile, card count, due now').set_defaults(f=cmd_status)
    d = sub.add_parser('decks', help='deck tree with new/learning/review counts')
    d.add_argument('--due', action='store_true', help='only decks with something due')
    d.add_argument('--depth', type=int, help='deepest level to show (0 = top)')
    d.set_defaults(f=cmd_decks)
    sub.add_parser('profiles', help='list profiles (* = open)').set_defaults(f=cmd_profiles)
    s = sub.add_parser('switch', help='switch profile (no sync)')
    s.add_argument('name')
    s.set_defaults(f=cmd_switch)
    r = sub.add_parser('rename-profile', help='rename a profile (no sync)')
    r.add_argument('old')
    r.add_argument('new')
    r.set_defaults(f=cmd_rename)
    x = sub.add_parser('actions', help='list add-on actions (✎ = writes)')
    x.add_argument('filter', nargs='?', default='')
    x.set_defaults(f=cmd_actions)
    c = sub.add_parser('call', help='call any action: anki call ankivnDeckList \'{"x":1}\'')
    c.add_argument('action')
    c.add_argument('json', nargs='?')
    c.set_defaults(f=cmd_call)
    i = sub.add_parser('import-reviews', help='record reviews from a JSON file (dry run unless --write)')
    i.add_argument('file')
    i.add_argument('--write', action='store_true')
    i.set_defaults(f=cmd_import)
    sub.add_parser('dialogs', help="list Anki's open dialogs with numbered controls").set_defaults(f=cmd_dialogs)
    for name, hlp in (('click', 'press a button (by number or text)'), ('check', 'tick a checkbox or list item'),
                      ('uncheck', 'untick a checkbox or list item'), ('select', 'select a list item'), ('set', 'set an input, text box or choice')):
        k = sub.add_parser(name, help=hlp)
        k.add_argument('control', help='number from `anki dialogs`, or its text')
        if name == 'set':
            k.add_argument('value')
        k.add_argument('--dialog', help='dialog id (default: the one in front)')
        k.set_defaults(f=cmd_act, cmd_name=name, **({} if name == 'set' else {'value': None}))
    k = sub.add_parser('close-dialog', help='close the dialog in front')
    k.add_argument('--dialog')
    k.set_defaults(f=cmd_close)
    k = sub.add_parser('shot', help='save a PNG of a dialog (or --dialog main)')
    k.add_argument('out', nargs='?', default='anki-dialog.png')
    k.add_argument('--dialog')
    k.set_defaults(f=cmd_shot)
    a = ap.parse_args()
    if not a.cmd:
        print('%s — %s\n' % (NAME, CREDIT))
        ap.print_help()
        return
    a.f(a)


if __name__ == '__main__':
    main()
