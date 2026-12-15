#!/usr/bin/env python3
"""Check the code samples in the wiki against the quality rules in AGENTS.md.

Usage (from the repository root):
    python3 scripts/check-samples.py                      # every page under docs/
    python3 scripts/check-samples.py docs/integrations    # a folder or single pages
    python3 scripts/check-samples.py --spec netlicensing.yaml   # use a local OpenAPI file
    python3 scripts/check-samples.py --strict             # warnings fail too

What it checks in every fenced code block:
  syntax   bash -n, Python compile, node --check, JSON parse (JSON fragments that do not start with { or [ are skipped)
  spec     NetLicensing calls against the official OpenAPI file: the endpoint exists for the method, and the form
           parameters sent with --data / --data-urlencode / -d exist for that endpoint
  body     a JSON Content-Type sent to the NetLicensing API (it expects application/x-www-form-urlencoded)
  ids      literal NetLicensing numbers in a command that does not use the public demo account (use YOUR_... placeholders)
  vars     upper-case shell variables that the page never defines (add `export NAME="YOUR_..."` at the top of the block)

The spec checks need PyYAML (`python3 -m pip install pyyaml`); without it they are skipped with a notice.
The OpenAPI file is fetched from https://netlicensing.io/NetLicensing-API/v2.x/netlicensing.yaml unless --spec is given.
Needs bash, and node for JavaScript blocks. Exit code 1 if there is any error (or any warning with --strict).
"""
import difflib, glob, json, os, re, subprocess, sys, tempfile, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC_URL = 'https://netlicensing.io/NetLicensing-API/v2.x/netlicensing.yaml'
args = sys.argv[1:]
STRICT = '--strict' in args
spec_path = args[args.index('--spec') + 1] if '--spec' in args else None
targets = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--spec')] or ['docs']

# ---------- OpenAPI ----------
OPS = {}
def load_spec():
    try:
        import yaml
    except ImportError:
        print('notice: PyYAML not installed, spec checks skipped (python3 -m pip install pyyaml)')
        return
    try:
        raw = open(spec_path).read() if spec_path else urllib.request.urlopen(SPEC_URL, timeout=30).read().decode()
    except Exception as e:
        print('notice: could not load the OpenAPI file (%s), spec checks skipped' % e)
        return
    d = yaml.safe_load(raw)

    def resolve(s, seen=()):
        if not isinstance(s, dict):
            return {}
        if '$ref' in s:
            if s['$ref'] in seen:
                return {}
            n = d
            for part in s['$ref'].lstrip('#/').split('/'):
                n = n[part]
            return resolve(n, seen + (s['$ref'],))
        props = {}
        for k in ('allOf', 'oneOf', 'anyOf'):
            for sub in s.get(k, []):
                props.update(resolve(sub, seen))
        props.update(s.get('properties', {}))
        return props

    for path, ops in d['paths'].items():
        for method, op in ops.items():
            if method in ('get', 'post', 'put', 'delete'):
                body = {}
                for v in op.get('requestBody', {}).get('content', {}).values():
                    body.update(resolve(v.get('schema', {})))
                OPS[(method.upper(), path)] = set(body)

def find_op(method, path):
    path = path.split('?')[0].rstrip('/')
    for (m, p), params in OPS.items():
        if m == method and re.match('^' + re.sub(r'\{[^}]+\}', '[^/]+', p) + '$', path):
            return params
    return None

# ---------- helpers ----------
def pages():
    out = []
    for t in targets:
        t = t if os.path.isabs(t) else os.path.join(ROOT, t)
        if os.path.isdir(t):
            out += glob.glob(os.path.join(t, '**', '*.md'), recursive=True)
        else:
            out.append(t)
    return sorted(p for p in out if '/_site/' not in p)

NL_URL = re.compile(r'https?://[^\s"\'\\]*netlicensing\.io/core/v2/rest(/[A-Za-z0-9_\-/{}<>.$:%]*)')
ID_PARAMS = ('licenseeNumber', 'licenseTemplateNumber', 'productNumber', 'productModuleNumber')
errors, warnings = [], []
def report(level, rel, line, kind, msg):
    (errors if level == 'error' else warnings).append('%s:%d [%s] %s' % (rel, line, kind, msg))

def syntax(lang, code):
    if lang in ('bash', 'sh', 'shell'):
        r = subprocess.run(['bash', '-n'], input=code, text=True, capture_output=True)
        return r.stderr.strip().split('\n')[-1] if r.returncode else None
    if lang == 'python':
        try:
            compile(code, 'sample', 'exec')
        except SyntaxError as e:
            return str(e)
    elif lang in ('javascript', 'js'):
        p = tempfile.mktemp(suffix='.mjs')
        open(p, 'w').write(code)
        r = subprocess.run(['node', '--check', p], capture_output=True, text=True)
        os.unlink(p)
        return r.stderr.strip().split('\n')[0] if r.returncode else None
    elif lang == 'json' and code.lstrip()[:1] in ('{', '[') and not re.search(r'<[A-Za-z_ ]+>', code):
        try:
            json.loads(code)
        except ValueError as e:
            return str(e)
    return None

def check_calls(rel, line, lang, code):
    if 'netlicensing.io/core/v2/rest' not in code:
        return
    # the public demo account (demo:demo, also as a base64 Authorization header) may use its real numbers
    uses_demo = bool(re.search(r'\bdemo:demo\b|--user\s+["\']?demo["\']?[: ]|Basic ZGVtbzpkZW1v', code))
    # 1. method + url: look at each curl command (a command ends at a line not continued by a backslash)
    cmds, cur = [], ''
    for l in code.split('\n'):
        cur += l + '\n'
        if not l.rstrip().endswith('\\'):
            cmds.append(cur); cur = ''
    for cmd in cmds:
        m = NL_URL.search(cmd)
        if not m or 'curl' not in cmd:
            continue
        path = re.sub(r'\$\{?[A-Za-z_]+\}?|<[^>]+>|\{[^}]+\}', 'X', m.group(1))
        method = (re.search(r'(?:-X|--request)\s+([A-Z]+)', cmd) or [None, None])[1]
        has_body = bool(re.search(r'--data|-d\s|--form|-F\s', cmd))
        as_query = bool(re.search(r'\s(?:-G|--get)\b', cmd))   # --get turns --data into a query string
        method = method or ('POST' if has_body and not as_query else 'GET')
        if re.search(r'Content-Type:\s*application/json', cmd, re.I) and method == 'POST':
            report('error', rel, line, 'body', 'JSON body sent to the NetLicensing API; it expects application/x-www-form-urlencoded')
        if OPS:
            params = find_op(method, path)
            if params is None:
                report('error', rel, line, 'spec', '%s %s is not an operation in the OpenAPI file' % (method, m.group(1)))
            elif not as_query:
                for dm in re.finditer(r'(?:--data(?:-urlencode)?|-d)\s+(?:"([^"]*)"|\'([^\']*)\'|(\S+))', cmd):
                    body = next(g for g in dm.groups() if g is not None)
                    for kv in body.split('&'):
                        k = kv.split('=')[0]
                        if k and re.match(r'^[A-Za-z][A-Za-z0-9]*$', k) and params and k not in params:
                            # other fields are stored as custom properties, so only a near miss of a real name is reported
                            close = difflib.get_close_matches(k, params, n=1, cutoff=0.8)
                            if close:
                                report('error', rel, line, 'spec', 'parameter "%s" in %s %s; did you mean "%s"?' % (k, method, m.group(1), close[0]))
        # 2. literal ids
        if not uses_demo:
            for k in ID_PARAMS:
                for vm in re.finditer(k + r'=([^&"\'\s\\]+)', cmd):
                    v = vm.group(1)
                    if not (v.startswith('YOUR_') or v.startswith('$') or v.startswith('<') or v.startswith('{')):
                        report('error', rel, line, 'ids', '%s=%s is a literal value; use a YOUR_... placeholder (or the demo account)' % (k, v))

def check_vars(rel, line, lang, code, defined_on_page):
    if lang not in ('bash', 'sh', 'shell'):
        return
    for v in dict.fromkeys(re.findall(r'\$\{?([A-Z][A-Z0-9_]{2,})\}?', code)):
        if v in ('PATH', 'HOME', 'PWD', 'USER') or v in defined_on_page:
            continue
        if not re.search(r'(^|\s|export\s)' + v + '=', code, re.M):
            report('warn', rel, line, 'vars', '$%s is never defined on the page; add export %s="YOUR_..." at the top' % (v, v))

def main():
    load_spec()
    n_pages = n_blocks = 0
    for f in pages():
        rel = os.path.relpath(f, ROOT)
        text = open(f).read()
        n_pages += 1
        defined = set(re.findall(r'(?:^|\s|export\s)([A-Z][A-Z0-9_]+)=', text, re.M))
        for m in re.finditer(r'^( *)```(\w*)\n(.*?)^\1```', text, re.S | re.M):
            lang, code = m.group(2), m.group(3)
            line = text[:m.start()].count('\n') + 1
            if m.group(1):
                code = re.sub(r'^' + m.group(1), '', code, flags=re.M)
            n_blocks += 1
            err = syntax(lang, code)
            if err:
                report('error', rel, line, 'syntax', '%s: %s' % (lang, err[:120]))
            check_calls(rel, line, lang, code)
            check_vars(rel, line, lang, code, defined)
    for w in warnings:
        print('warn  ', w)
    for e in errors:
        print('ERROR ', e)
    print('%d pages, %d code blocks: %d errors, %d warnings' % (n_pages, n_blocks, len(errors), len(warnings)))
    sys.exit(1 if errors or (STRICT and warnings) else 0)

main()
