#!/usr/bin/env python3
"""Make sure every Prism One page carries the favicon. Safe to run repeatedly.

Usage: python3 tools/add-favicon.py [files...]   (default: every *.html in the repo root)

Run it as the LAST step of every build, after encall.sh (StaticCrypt), on the
files that get deployed. It handles both kinds of page:
  - normal pages: adds the <link> tags before </head>
  - StaticCrypt password pages: adds the <link> tags to the password screen
    and re-attaches the icon after unlock (unlocking replaces the document).
Favicon files (favicon.svg, favicon.ico, favicon-32.png, apple-touch-icon.png)
live in the repo root and must be deployed next to the pages.
"""
import glob, os, sys

LINKS = '''        <link rel="icon" type="image/svg+xml" href="favicon.svg" />
        <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png" />
        <link rel="icon" href="favicon.ico" sizes="48x48" />
        <link rel="apple-touch-icon" href="apple-touch-icon.png" />
'''
WRITE = '            document.write(plainHTML);\n            document.close();'
KEEP = WRITE + '''
            // keep the favicon after the decrypted page replaces this document
            if (!document.querySelector('link[rel~="icon"]')) {
                [["image/svg+xml", "favicon.svg"], ["image/png", "favicon-32.png"], [null, "favicon.ico"]].forEach(function (i) {
                    var l = document.createElement("link");
                    l.rel = "icon"; if (i[0]) l.type = i[0]; l.href = new URL(i[1], location.href).href;
                    document.head.appendChild(l);
                });
            }'''

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
files = sys.argv[1:] or sorted(glob.glob(os.path.join(root, '*.html')))
for f in files:
    s = open(f, encoding='utf-8').read()
    n = s
    if 'rel="icon"' not in n:
        assert n.count('</head>') >= 1, f + ': no </head>'
        n = n.replace('</head>', LINKS + '    </head>', 1)
    if 'staticrypt-html' in n and 'keep the favicon' not in n:
        assert n.count(WRITE) == 1, f + ': StaticCrypt template changed, update this script'
        n = n.replace(WRITE, KEEP, 1)
    # no "Password required" tab title or spinner flash while a remembered login unlocks the page
    if 'staticrypt-html' in n and 'sc-quiet' not in n:
        n = n.replace('</style>', '/* sc-quiet */ #staticrypt_loading { opacity: 0; animation: spin .8s linear infinite, scshow .2s .9s forwards; }\n@keyframes scshow { to { opacity: 1; } }\n</style>', 1)
    if os.path.basename(f) == 'admin.html':
        n = n.replace('<title>Password required</title>', '<title>Prism One Admin</title>', 1)
    # each page keeps its own saved login, so opening one protected page never logs you out of another
    if 'staticrypt-html' in n:
        name = os.path.basename(f)[:-5]
        n = n.replace('rememberPassphraseKey: "staticrypt_passphrase"', 'rememberPassphraseKey: "staticrypt_passphrase_' + name + '"')
        n = n.replace('rememberExpirationKey: "staticrypt_expiration"', 'rememberExpirationKey: "staticrypt_expiration_' + name + '"')
    if n != s:
        open(f, 'w', encoding='utf-8').write(n); print('updated', os.path.basename(f))
    else:
        print('ok     ', os.path.basename(f))
