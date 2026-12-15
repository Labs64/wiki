#!/usr/bin/env python3
"""Generate the wiki's diagrams as standalone, themed SVG files.

Usage (from the repository root):
    python3 scripts/gen-diagrams.py          # write all SVGs under docs/assets/images/
    python3 scripts/gen-diagrams.py --md     # also refresh the "Text version" blocks in the pages

Every diagram is defined in this file (data first, drawing second), so a change to a flow
means editing its spec here and re-running the script. Colors follow the wiki CSS
(--cl-* variables); fonts follow the wiki theme's system font stack, because SVG loaded
through <img> cannot fetch web fonts. A dark variant follows prefers-color-scheme.

The "Text version" block under each image is a plain HTML <details> list between
<!-- diagram-text:SLUG --> markers, so crawlers, screen readers and llms-full.txt get the
same information as the picture. The image itself is inserted into the page by hand once.
"""
import html, json, os, re, sys
from xml.sax.saxutils import escape as esc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'docs', 'assets', 'images')
OUT = IMG
WRITE_MD = '--md' in sys.argv
TEXT = {}          # slug -> list of strings or ('h', heading)

CSS = """
:root{--bg:#f5f6fa;--node:#ffffff;--ink:#302d36;--muted:#5c5962;--soft:#6b6872;--line:#d9d4de;
--accent:#e14817;--accent-ink:#b93a0f;--tint:#fff1ea}
@media (prefers-color-scheme:dark){:root{--bg:#302d36;--node:#3a3741;--ink:#e6e1e8;--muted:#b3afba;
--soft:#a29ea9;--line:#52505a;--accent:#ff6a3d;--accent-ink:#ffb597;--tint:#3a1f15}}
.bg{fill:var(--bg);stroke:var(--line)}
.sans{font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Helvetica,Roboto,Noto,"Segoe UI",Arial,sans-serif}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.name{font-size:13px;font-weight:600;fill:var(--ink)}
.sub{font-size:10px;fill:var(--soft)}
.lab{font-size:11px;fill:var(--ink)}
.lab-a{font-size:11px;fill:var(--accent-ink);font-weight:600}
.eyebrow{font-size:9px;letter-spacing:.14em;fill:var(--soft)}
.node{fill:var(--node);stroke:var(--muted);stroke-width:1.2}
.node-f{fill:var(--tint);stroke:var(--accent);stroke-width:1.5}
.life{stroke:var(--line);stroke-width:1;stroke-dasharray:3 3;fill:none}
.act{fill:var(--node);stroke:var(--muted);stroke-width:.8}
.mask{fill:var(--bg)}
.call{stroke:var(--muted);stroke-width:1.4;fill:none}
.ret{stroke:var(--muted);stroke-width:1.4;stroke-dasharray:5 4;fill:none}
.acc{stroke:var(--accent);stroke-width:1.8;fill:none}
.hd{stroke:var(--line);stroke-width:1;stroke-dasharray:4 3}
.m-c{fill:var(--muted)}.m-a{fill:var(--accent)}
"""

DEFS = """<marker id="{p}-ac" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><polygon class="m-c" points="0,0 9,4 0,8"/></marker>
<marker id="{p}-aa" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><polygon class="m-a" points="0,0 9,4 0,8"/></marker>"""


def head(slug, w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="{slug}-title {slug}-desc">\n'
            f'<title id="{slug}-title">{esc(title)}</title>\n<desc id="{slug}-desc">{esc(desc)}</desc>\n'
            f'<style>{CSS}</style>\n<defs>{DEFS.format(p=slug)}</defs>\n'
            f'<rect class="bg" x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8"/>\n')


def tw(s, px):  # mono width estimate
    return len(s) * px * 0.62


def sequence(slug, title, desc, actors, msgs, acts=(), W=880):
    """actors: (name, sub, focal). msgs: dict(k='msg'|'self'|'band', a, b, label, sub, st='call'|'ret'|'acc')"""
    n = len(actors)
    m = 36
    bw = 232 if n <= 3 else (184 if n == 4 else 144)
    step = (W - 2 * m - bw) / (n - 1)
    cx = [round(m + bw / 2 + i * step) for i in range(n)]
    top, bh = 28, 52
    y = top + bh + 20
    rows = []
    for mg in msgs:
        k = mg['k']
        if k == 'msg':
            h = 64 if mg.get('sub') else 48
            rows.append((mg, y, h, y + 32)); y += h
        elif k == 'self':
            rows.append((mg, y, 56, y + 12)); y += 56
        else:
            rows.append((mg, y, 44, y + 22)); y += 44
    H = y + 20
    steps = []
    for mg in msgs:
        if mg['k'] == 'band':
            steps.append(('h', mg['label'][0].upper() + mg['label'][1:]))
        elif mg['k'] == 'self':
            steps.append(f"{actors[mg['a']][0]}: {mg['label']}")
        else:
            steps.append(f"{actors[mg['a']][0]} \u2192 {actors[mg['b']][0]}: {mg['label']}" + (f" ({mg['sub']})" if mg.get('sub') else ''))
    TEXT[slug] = steps
    out = [head(slug, W, H, title, desc)]
    for i, (name, sub, foc) in enumerate(actors):
        assert len(name) * 7.8 < bw - 12, (slug, name)
        out.append(f'<line class="life" x1="{cx[i]}" y1="{top+bh}" x2="{cx[i]}" y2="{H-20}"/>')
    for lane, i0, i1 in acts:
        ya = rows[i0][3] - 12
        yb = rows[i1][3] + 12
        out.append(f'<rect class="act" x="{cx[lane]-4}" y="{ya}" width="8" height="{yb-ya}"/>')
    arrows, labels = [], []
    for mg, y0, h, ly in rows:
        k = mg['k']
        if k == 'band':
            arrows.append(f'<line class="hd" x1="{m}" y1="{ly}" x2="{W-m}" y2="{ly}"/>')
            t = mg['label'].upper()
            labels.append(f'<rect class="mask" x="{W//2 - tw(t,9)/2 - 10:.0f}" y="{ly-9}" width="{tw(t,9)+20:.0f}" height="18"/>'
                          f'<text class="eyebrow mono" x="{W//2}" y="{ly+3}" text-anchor="middle">{esc(t)}</text>')
            continue
        st = mg.get('st', 'call')
        cls = {'call': 'call', 'ret': 'ret', 'acc': 'acc'}[st]
        mk = f'{slug}-aa' if st == 'acc' else f'{slug}-ac'
        tcls = 'lab-a' if st == 'acc' else 'lab'
        if k == 'self':
            x = cx[mg['a']]
            arrows.append(f'<path class="{cls}" d="M{x+4} {ly} h22 q6 0 6 6 v10 q0 6 -6 6 h-16" marker-end="url(#{mk})"/>')
            t = mg['label']
            labels.append(f'<text class="{tcls} mono" x="{x+44}" y="{ly+21}">{esc(t)}</text>')
            continue
        a, b = cx[mg['a']], cx[mg['b']]
        d = 1 if b > a else -1
        x1, x2 = a + 5 * d, b - 5 * d
        arrows.append(f'<line class="{cls}" x1="{x1}" y1="{ly}" x2="{x2}" y2="{ly}" marker-end="url(#{mk})"/>')
        mid = (a + b) / 2
        t = mg['label']
        wlab = tw(t, 11) + 12
        assert wlab < abs(b - a) - 16, (slug, t, wlab, abs(b - a))
        labels.append(f'<rect class="mask" x="{mid-wlab/2:.0f}" y="{ly-24}" width="{wlab:.0f}" height="16"/>'
                      f'<text class="{tcls} mono" x="{mid:.0f}" y="{ly-12}" text-anchor="middle">{esc(t)}</text>')
        if mg.get('sub'):
            s = mg['sub']
            ws = tw(s, 10) + 12
            assert ws < abs(b - a) - 16, (slug, s, ws, abs(b - a))
            labels.append(f'<rect class="mask" x="{mid-ws/2:.0f}" y="{ly+9}" width="{ws:.0f}" height="16"/>'
                          f'<text class="sub mono" x="{mid:.0f}" y="{ly+21}" text-anchor="middle">{esc(s)}</text>')
    out += arrows + labels
    for i, (name, sub, foc) in enumerate(actors):
        x = cx[i] - bw // 2
        out.append(f'<rect class="{"node-f" if foc else "node"}" x="{x}" y="{top}" width="{bw}" height="{bh}" rx="6"/>'
                   f'<text class="name sans" x="{cx[i]}" y="{top+22}" text-anchor="middle">{esc(name)}</text>'
                   f'<text class="sub mono" x="{cx[i]}" y="{top+38}" text-anchor="middle">{esc(sub)}</text>')
    out.append('</svg>\n')
    return '\n'.join(out)


# ---------- standard webhook receiver flow ----------
def std(slug, platform, event, steps, src_sub='notification source', evsub=None):
    """steps: ('self',txt) | ('back',txt) | ('lic', licensee_number, license_number)"""
    msgs = [dict(k='msg', a=0, b=1, label=event, sub=evsub)]
    for s in steps:
        if s[0] == 'self':
            msgs.append(dict(k='self', a=1, label=s[1]))
        elif s[0] == 'back':
            msgs.append(dict(k='msg', a=1, b=0, label=s[1]))
        else:
            msgs.append(dict(k='msg', a=1, b=2, label='POST /licensee', sub=f'number={s[1]}'))
            msgs.append(dict(k='msg', a=1, b=2, label='POST /license', sub=f'number={s[2]}', st='acc'))
    msgs.append(dict(k='msg', a=1, b=0, label='2xx', st='ret'))
    actors = [(platform, src_sub, False), ('Your receiver', 'your code', False), ('NetLicensing', 'REST API', True)]
    return sequence(slug, f'{platform} to NetLicensing: webhook flow',
                    f'{platform} sends {event} to your receiver, which verifies it, creates a licensee and a license in NetLicensing, and answers 2xx.',
                    actors, msgs, acts=[(1, 0, len(msgs) - 1)], W=920)


V = ('self', 'verify signature')
STD = {
 'billing-platforms/2checkout': ('2Checkout', 'IPN COMPLETE', [V, ('lic', 'ext. ref', 'REFNO-item')]),
 'billing-platforms/authorize-net': ('Authorize.Net', 'authcapture.created', [V, ('back', 'get transaction (API)'), ('lic', 'customer id', 'trans id')]),
 'billing-platforms/bluesnap': ('BlueSnap', 'RECURRING IPN', [('self', 'check URL secret path'), ('lic', 'shopper', 'ref. number')]),
 'billing-platforms/braintree': ('Braintree', 'charged_successfully', [('self', 'SDK parse (verifies)'), ('lic', 'customer', 'sub-cycle')]),
 'billing-platforms/chargebee': ('Chargebee', 'subscription_renewed', [('self', 'check Basic auth'), ('lic', 'cust_...', 'inv_...')]),
 'billing-platforms/chargeover': ('ChargeOver', 'package generate', [('self', 'compare shared token'), ('back', 'GET package (API)'), ('lic', 'customer id', 'pkg-period')]),
 'billing-platforms/cleverbridge': ('Cleverbridge', 'PaidOrder', [('self', 'check Basic auth'), ('lic', 'customer', 'purchase')]),
 'billing-platforms/frisbii': ('Frisbii', 'invoice_settled', [V, ('back', 'GET invoice (API)'), ('lic', 'customer', 'invoice')]),
 'billing-platforms/gumroad': ('Gumroad', 'sale ping', [V, ('lic', 'email', 'sale_id')]),
 'billing-platforms/lago': ('Lago', 'subscription.started', [V, ('lic', 'ext. customer', 'external_id')]),
 'billing-platforms/lemon-squeezy': ('Lemon Squeezy', 'payment_success', [V, ('lic', 'customer id', 'invoice id')]),
 'billing-platforms/maxio': ('Maxio', 'renewal_success', [V, ('lic', 'customer id', 'sub-period')]),
 'billing-platforms/metronome': ('Metronome', 'contract.start', [V, ('lic', 'customer_id', 'contract_id')]),
 'billing-platforms/mollie': ('Mollie', 'id=tr_...', [('self', 'nothing to verify'), ('back', 'GET /v2/payments/{id}'), ('lic', 'cst_...', 'tr_...')]),
 'billing-platforms/orb': ('Orb', 'subscription.started', [V, ('lic', 'ext. customer', 'sub id')]),
 'billing-platforms/paddle': ('Paddle', 'transaction.completed', [V, ('lic', 'ctm_...', 'txn_...')]),
 'billing-platforms/paykickstart': ('PayKickstart', 'sales IPN', [V, ('lic', 'email', 'transaction_id')]),
 'billing-platforms/paypal-subscriptions': ('PayPal', 'PAYMENT.SALE.COMPLETED', [('self', 'keep headers + body'), ('back', 'verify-webhook-signature'), ('lic', 'payer id', 'sale id')]),
 'billing-platforms/payproglobal': ('PayPro Global', 'OrderCharged', [('self', 'verify SIGNATURE'), ('lic', 'customer', 'ORDER_ID')]),
 'billing-platforms/recurly': ('Recurly', 'subscription renewed', [V, ('back', 'GET account (API)'), ('lic', 'account code', 'uuid-period')]),
 'billing-platforms/sendowl': ('SendOwl', 'new_payment', [V, ('lic', 'email', 'order-period')]),
 'billing-platforms/shopify': ('Shopify', 'orders/paid', [V, ('lic', 'customer.id', 'order-item')]),
 'billing-platforms/shopware': ('Shopware', 'order paid', [V, ('lic', 'customer no.', 'order-line')]),
 'billing-platforms/stripe-billing': ('Stripe', 'invoice.paid', [V, ('lic', 'cus_...', 'in_...')]),
 'billing-platforms/woocommerce': ('WooCommerce', 'order.updated', [V, ('lic', 'customer', 'order-item')]),
 'billing-platforms/zuora': ('Zuora', 'callout: Renewal', [V, ('lic', 'account no.', 'sub-term')]),
 'crm/pipedrive': ('Pipedrive', 'deal change (won)', [('self', 'check Basic auth'), ('lic', 'person id', 'deal id')]),
 'crm/hubspot': ('HubSpot', 'Send a webhook (grant)', [('self', 'check API key header'), ('lic', 'hs-company-<id>', 'hs-license-<id>-<tpl>')]),
 'marketplaces/aws-marketplace': ('AWS (SQS)', 'subscribe-success', [('self', 'IAM-protected queue'), ('lic', 'AWS account', 'agreement')]),
 'marketplaces/azure-marketplace': ('Microsoft', 'Subscribe', [('self', 'validate Entra JWT'), ('back', 'GET operation'), ('lic', 'subscriptionId', 'sub-term')]),
 'marketplaces/google-cloud-marketplace': ('Pub/Sub', 'ENTITLEMENT_ACTIVE', [('self', 'IAM-protected topic'), ('back', 'approve + GET'), ('lic', 'account id', 'entitlement')]),
}

FILES = {}  # md path -> (slug, svg)
for k, (plat, ev, steps) in STD.items():
    slug = k.split('/')[1] + '-flow'
    FILES[k] = (slug, std(slug, plat, ev, steps, src_sub='event source' if 'marketplaces' in k else 'notification source'))


# ---------- automation ----------
def automation(slug, tool_title):
    actors = [('NetLicensing', 'notification source', True), ('Automation tool', 'Zapier, n8n, ...', False),
              ('Other apps / NetLicensing', 'target', False)]
    msgs = [dict(k='msg', a=0, b=1, label='notification (POST)', sub='trigger: webhook'),
            dict(k='self', a=1, label='steps: filter, map'),
            dict(k='msg', a=1, b=2, label='action: HTTP request', sub='e.g. POST /license', st='acc')]
    return sequence(slug, 'NetLicensing notification to an automation tool',
                    'NetLicensing posts a notification to a webhook trigger; the automation tool filters and maps it, then calls another app or the NetLicensing API.',
                    actors, msgs, acts=[(1, 0, 2)], W=920)

FILES['automation/zapier'] = ('zapier-flow', automation('zapier-flow', 'Zapier'))
FILES['automation/n8n'] = ('n8n-flow', automation('n8n-flow', 'n8n'))
FILES['automation/make'] = ('make-flow', automation('make-flow', 'Make'))

FILES['automation/azure-logic-apps'] = ('azure-logic-apps-flow', sequence(
    'azure-logic-apps-flow', 'NetLicensing notification to a Logic Apps workflow',
    'NetLicensing posts a notification to a Logic Apps Request trigger; the workflow runs connector steps and an HTTP action that deactivates a license.',
    [('NetLicensing', 'notification source', True), ('Logic Apps workflow', 'Request trigger', False), ('NetLicensing / other apps', 'target', False)],
    [dict(k='msg', a=0, b=1, label='notification', sub='Request trigger (SAS URL)'),
     dict(k='self', a=1, label='connector steps'),
     dict(k='msg', a=1, b=2, label='HTTP action (Basic, apiKey)', sub='POST /license/{n} active=false', st='acc')],
    acts=[(1, 0, 2)], W=960))

FILES['automation/activepieces'] = ('activepieces-flow', sequence(
    'activepieces-flow', 'NetLicensing notification to an Activepieces flow',
    'NetLicensing posts a notification to an Activepieces Catch Webhook trigger; the flow runs its steps and a Send HTTP request step that creates a license.',
    [('NetLicensing', 'notification source', True), ('Activepieces flow', 'Catch Webhook', False), ('NetLicensing / other apps', 'target', False)],
    [dict(k='msg', a=0, b=1, label='notification', sub='Catch Webhook (Authentication: None)'),
     dict(k='self', a=1, label='steps: filter, map'),
     dict(k='msg', a=1, b=2, label='Send HTTP request (Basic, apiKey)', sub='POST /license, Raw form body', st='acc')],
    acts=[(1, 0, 2)], W=960))

FILES['automation/power-automate'] = ('power-automate-flow', sequence(
    'power-automate-flow', 'NetLicensing notification to a Power Automate flow',
    'NetLicensing posts a notification to a Power Automate HTTP request trigger set to Anyone; the flow runs its steps and an HTTP action that creates a license.',
    [('NetLicensing', 'notification source', True), ('Power Automate flow', 'HTTP request trigger', False), ('NetLicensing / other apps', 'target', False)],
    [dict(k='msg', a=0, b=1, label='notification', sub='When an HTTP request is received (Anyone)'),
     dict(k='self', a=1, label='steps: condition, actions'),
     dict(k='msg', a=1, b=2, label='HTTP action (Basic, apiKey)', sub='POST /license, form body', st='acc')],
    acts=[(1, 0, 2)], W=960))

FILES['automation/node-red'] = ('node-red-flow', sequence(
    'node-red-flow', 'NetLicensing notification to a Node-RED flow',
    'NetLicensing posts a notification to a Node-RED HTTP In node, which answers 200; the flow reads the event and an HTTP Request node creates a license.',
    [('NetLicensing', 'notification source', True), ('Node-RED flow', 'HTTP In node', False), ('NetLicensing / device', 'target', False)],
    [dict(k='msg', a=0, b=1, label='notification', sub='HTTP In (POST), HTTP Response 200'),
     dict(k='self', a=1, label='function: read event'),
     dict(k='msg', a=1, b=2, label='HTTP Request (Basic, apiKey)', sub='POST /license, form body', st='acc')],
    acts=[(1, 0, 2)], W=960))

FILES['automation/slack'] = ('slack-flow', sequence(
    'slack-flow', 'NetLicensing notification to Slack',
    'When an event such as LICENSEE_CREATED happens, NetLicensing posts a text message to a Slack incoming webhook URL, which shows it in a channel.',
    [('NetLicensing', 'notification source', True), ('Slack', 'incoming webhook', False)],
    [dict(k='self', a=0, label='LICENSEE_CREATED happens'),
     dict(k='msg', a=0, b=1, label='POST {"text": "..."}', sub='incoming webhook URL', st='acc'),
     dict(k='self', a=1, label='message in #channel')], W=760))

# ---------- identity ----------
FILES['identity/entra-id'] = ('entra-id-flow', sequence(
    'entra-id-flow', 'Microsoft Entra ID token issuance with a license check',
    'A user signs in; Entra ID calls your API at OnTokenIssuanceStart, your API validates the license in NetLicensing, and Entra ID adds the claims to the token.',
    [('User', 'signs in', False), ('Entra ID', 'identity provider', False), ('Your API', 'custom extension', False), ('NetLicensing', 'REST API', True)],
    [dict(k='msg', a=0, b=1, label='sign in'),
     dict(k='msg', a=1, b=2, label='OnTokenIssuanceStart'),
     dict(k='msg', a=2, b=3, label='POST .../validate', st='acc'),
     dict(k='msg', a=3, b=2, label='valid, expires', st='ret'),
     dict(k='msg', a=2, b=1, label='provideClaimsForToken', sub='claims mapping policy', st='ret'),
     dict(k='msg', a=1, b=0, label='token', st='ret')], W=960))

FILES['identity/auth0'] = ('auth0-flow', sequence(
    'auth0-flow', 'Auth0 Post Login Action with a license check',
    'A user signs in; the Auth0 Post Login Action validates the licensee in NetLicensing and adds a custom claim to the tokens, or denies the login.',
    [('User', 'signs in', False), ('Auth0', 'Post Login Action', False), ('NetLicensing', 'REST API', True)],
    [dict(k='msg', a=0, b=1, label='sign in'),
     dict(k='msg', a=1, b=2, label='POST .../validate', sub='dryRun=true, within the 20 s limit', st='acc'),
     dict(k='msg', a=2, b=1, label='valid, expires', st='ret'),
     dict(k='msg', a=1, b=0, label='tokens with custom claim', sub='or api.access.deny', st='ret')], W=960))

FILES['identity/okta'] = ('okta-flow', sequence(
    'okta-flow', 'Okta token inline hook with a license check',
    'A user signs in; Okta calls your service through a token inline hook, your service validates the license in NetLicensing within 3 seconds, and Okta adds the claim to the token.',
    [('User', 'signs in', False), ('Okta', 'identity provider', False), ('Your service', 'inline hook', False), ('NetLicensing', 'REST API', True)],
    [dict(k='msg', a=0, b=1, label='sign in'),
     dict(k='msg', a=1, b=2, label='token inline hook'),
     dict(k='msg', a=2, b=3, label='POST .../validate', st='acc'),
     dict(k='msg', a=3, b=2, label='valid, expires', st='ret'),
     dict(k='msg', a=2, b=1, label='commands (claim)', sub='within 3 seconds', st='ret'),
     dict(k='msg', a=1, b=0, label='token', st='ret')], W=960))

FILES['identity/keycloak'] = ('keycloak-flow', sequence(
    'keycloak-flow', 'Keycloak: license status pushed into a user attribute',
    'NetLicensing sends a notification to your service; your service updates a Keycloak user attribute through the Admin REST API; at sign-in a token mapper puts the attribute into the token.',
    [('User', 'signs in', False), ('Keycloak', 'token mapper', False), ('Your service', 'receiver', False), ('NetLicensing', 'notification source', True)],
    [dict(k='msg', a=3, b=2, label='notification', sub='LICENSE_CREATED, ...'),
     dict(k='self', a=2, label='validate (dryRun=true)'),
     dict(k='msg', a=2, b=1, label='PUT .../users/{id}', sub='licensed, license_expires', st='acc'),
     dict(k='msg', a=1, b=2, label='204 No Content', st='ret'),
     dict(k='band', label='later, at sign-in'),
     dict(k='msg', a=0, b=1, label='sign in'),
     dict(k='msg', a=1, b=0, label='token with claim', sub='token mapper', st='ret')], W=960))

FILES['crm/zendesk'] = ('zendesk-flow', sequence(
    'zendesk-flow', 'Zendesk ticket trigger adds the license status as an internal note',
    'A Zendesk trigger sends a webhook when a ticket is created; your receiver validates the customer in NetLicensing and adds the result to the ticket as an internal note.',
    [('Zendesk', 'trigger + webhook', False), ('Your receiver', 'your code', False), ('NetLicensing', 'REST API', True)],
    [dict(k='msg', a=0, b=1, label='webhook (JSON, signed)', sub='12 second timeout'),
     dict(k='self', a=1, label='verify signature'),
     dict(k='msg', a=1, b=2, label='POST .../validate', sub='dryRun=true', st='acc'),
     dict(k='msg', a=2, b=1, label='valid, expires', st='ret'),
     dict(k='msg', a=1, b=0, label='PUT /tickets/{id}', sub='internal note: public false', st='acc')],
    acts=[(1, 0, 4)], W=920))

# ---------- fastspring ----------
FILES['gateway/fastspring'] = ('fastspring-gateway-flow', sequence(
    'fastspring-gateway-flow', 'FastSpring to NetLicensing Gateway: license key flow',
    'After an order, FastSpring posts a Remote Server Request to the NetLicensing Gateway, which checks the security hash, creates licensees and licenses, and returns the licensee numbers for the buyer e-mail.',
    [('Buyer', 'places order', False), ('FastSpring', 'store', False), ('NetLicensing Gateway', 'connector', False), ('NetLicensing', 'REST API', True)],
    [dict(k='msg', a=0, b=1, label='order'),
     dict(k='msg', a=1, b=2, label='POST /fastspring/codegen/', sub='form fields'),
     dict(k='self', a=2, label='check security_request_hash'),
     dict(k='msg', a=2, b=3, label='create licensee(s)'),
     dict(k='msg', a=2, b=3, label='create licenses', st='acc'),
     dict(k='msg', a=2, b=1, label='licensee numbers', sub='one per line, plain text', st='ret'),
     dict(k='msg', a=1, b=0, label='e-mail', st='ret')], W=1040))

FILES['billing-platforms/fastspring'] = ('fastspring-receiver-flow', sequence(
    'fastspring-receiver-flow', 'FastSpring first order to NetLicensing through your receiver',
    'After an order, FastSpring sends a signed order.completed webhook to your receiver, which verifies it, creates a licensee and a license in NetLicensing and answers 200.',
    [('Buyer', 'places order', False), ('FastSpring', 'webhook source', False), ('Your receiver', 'your code', False), ('NetLicensing', 'REST API', True)],
    [dict(k='msg', a=0, b=1, label='order'),
     dict(k='msg', a=1, b=2, label='order.completed (signed)', sub='verify X-FS-Signature'),
     dict(k='msg', a=2, b=3, label='POST /licensee', sub='number = FastSpring account id'),
     dict(k='msg', a=2, b=3, label='POST /license', sub='number = <order id>-<product>', st='acc'),
     dict(k='msg', a=2, b=1, label='200', st='ret')], W=960))
FASTSPRING_LATER = ('fastspring-later-flow', sequence(
    'fastspring-later-flow', 'FastSpring later events and validation',
    'Later billing periods create one more license, returns and chargebacks deactivate it, and your application validates the licensee directly in NetLicensing.',
    [('FastSpring', 'webhook source', False), ('Your receiver', 'your code', False), ('NetLicensing', 'REST API', True), ('Your app', 'validates', False)],
    [dict(k='msg', a=0, b=1, label='subscription.charge.completed'),
     dict(k='msg', a=1, b=2, label='POST /license', sub='one per new billing period'),
     dict(k='msg', a=0, b=1, label='return.created / chargeback'),
     dict(k='msg', a=1, b=2, label='POST /license/{n}', sub='active=false'),
     dict(k='band', label='in your app'),
     dict(k='msg', a=3, b=2, label='validate', sub='POST /licensee/{email}/validate', st='acc')], W=960))


# ---------- overviews ----------
def box(x, y, w, h, name, subs, foc=False):
    names = [name] if isinstance(name, str) else name
    s = f'<rect class="{"node-f" if foc else "node"}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'
    lines = [(n_, 'name sans') for n_ in names] + [(u, 'sub mono') for u in subs]
    ty = y + (h - 18 * len(names) - 14 * len(subs)) // 2 + 14
    for i, (txt, c) in enumerate(lines):
        s += f'<text class="{c}" x="{x+w//2}" y="{ty}" text-anchor="middle">{esc(txt)}</text>'
        ty += 18 if c.startswith('name') else 14
    return s


def lbl(cx_, ly, t, acc=False):
    w = tw(t, 9) + 18
    return (f'<rect class="mask" x="{cx_-w/2:.0f}" y="{ly-9}" width="{w:.0f}" height="18"/>'
            f'<text class="eyebrow mono" x="{cx_}" y="{ly+3}" text-anchor="middle" style="font-weight:600;fill:var(--{"accent-ink" if acc else "muted"})">{esc(t)}</text>')

# integrations/index: sell / notify / build
W, H = 1000, 360
s = head('integrations-overview', W, H, 'How NetLicensing connects to your stack',
         'Shops, billing platforms and marketplaces sell through a webhook receiver into NetLicensing; NetLicensing notifies CRM, chat and automation tools; your own systems build on the REST API.')
s += ('<line class="acc" x1="276" y1="132" x2="388" y2="132" marker-end="url(#integrations-overview-aa)"/>'
      '<line class="call" x1="612" y1="132" x2="724" y2="132" marker-end="url(#integrations-overview-ac)"/>'
      '<line class="call" x1="500" y1="248" x2="500" y2="188" marker-end="url(#integrations-overview-ac)"/>')
s += lbl(332, 118, 'SELL', True) + lbl(668, 118, 'NOTIFY') + lbl(536, 220, 'BUILD')
s += box(40, 84, 232, 96, ['Shop, billing platform,', 'cloud marketplace'], ['webhook, then your receiver'])
s += box(388, 84, 224, 96, 'NetLicensing', ['licenses, licensees, validation'], True)
s += box(728, 84, 232, 96, ['CRM, Slack, Zapier,', 'n8n, Logic Apps'], ['webhook notifications'])
s += box(160, 248, 680, 80, 'Your product, back office, identity provider, AI agent', ['REST API, client libraries, MCP'])
s += '</svg>\n'
FILES['index'] = ('integrations-overview', s)

# marketplaces/index
W, H = 1056, 188
s = head('marketplaces-flow', W, H, 'Cloud marketplace purchase to NetLicensing license',
         'A buyer purchases in a marketplace; the marketplace notifies your service, which resolves the buyer, approves and maps the purchase, then creates a licensee and license in NetLicensing.')
bx = [32, 312, 592, 872]
ay = 84
for i in range(3):
    x1, x2 = bx[i] + 152 + 4, bx[i + 1] - 4
    cls, mk = ('acc', 'aa') if i == 2 else ('call', 'ac')
    s += f'<line class="{cls}" x1="{x1}" y1="{ay}" x2="{x2}" y2="{ay}" marker-end="url(#marketplaces-flow-{mk})"/>'
mid2 = (bx[1] + 152 + bx[2]) // 2
s += lbl(mid2, 66, 'NOTIFICATION')
s += ('<text class="sub mono" x="%d" y="104" text-anchor="middle">SNS / EventBridge,</text>'
      '<text class="sub mono" x="%d" y="118" text-anchor="middle">webhook, Pub/Sub</text>') % (mid2, mid2)
s += box(bx[0], 52, 152, 64, 'Buyer', [])
s += box(bx[1], 52, 152, 64, 'Marketplace', ['AWS, Microsoft, Google'])
s += box(bx[2], 52, 152, 64, 'Your service', ['resolve, approve, map'])
s += box(bx[3], 52, 152, 64, 'NetLicensing', ['licensee, license'], True)
s += '</svg>\n'
FILES['marketplaces/index'] = ('marketplaces-flow', s)


def flow(slug, title, desc, nodes, labels, W, bw):
    n = len(nodes); m = 32
    step = (W - 2 * m - bw) / (n - 1)
    H = 188
    s = head(slug, W, H, title, desc)
    xs = [round(m + i * step) for i in range(n)]
    for i in range(n - 1):
        x1, x2 = xs[i] + bw + 4, xs[i + 1] - 4
        last = i == n - 2
        s += f'<line class="{"acc" if last else "call"}" x1="{x1}" y1="84" x2="{x2}" y2="84" marker-end="url(#{slug}-{"aa" if last else "ac"})"/>'
        if labels[i]:
            s += lbl((x1 + x2) // 2, 66, labels[i], last)
    for x, (name, subs, foc) in zip(xs, nodes):
        s += box(x, 52, bw, 64, name, subs, foc)
    return s + '</svg>\n'

FILES['billing-platforms/index'] = ('billing-platforms-flow', flow(
    'billing-platforms-flow', 'Billing platform webhook to NetLicensing',
    'A billing platform sends a webhook for each sale, renewal or cancellation to your receiver, which verifies and maps it and calls the NetLicensing REST API to create a licensee and license.',
    [('Billing platform', ['sale, renewal, cancellation'], False), ('Your receiver', ['verify, map, call the API'], False),
     ('NetLicensing', ['licensee, license'], True)], ['WEBHOOK', 'REST API'], 920, 232))
FILES['identity/index'] = ('identity-flow', flow(
    'identity-flow', 'Sign-in with a license check',
    'A user signs in; the identity provider calls your service through a hook while it builds the token, and your service validates the license in NetLicensing and adds claims.',
    [('User', ['signs in'], False), ('Identity provider', ['token being built'], False),
     ('Your service', ['adds claims'], False), ('NetLicensing', ['licensee, licenses'], True)], ['', 'HOOK', 'VALIDATE'], 1056, 168))


# ---------- starter kits ----------
FILES['starter-kits/laravel-membership-management'] = ('laravel-membership-flow', sequence(
    'laravel-membership-flow', 'A Laravel application checks a membership in NetLicensing',
    'A user opens a paid area; the Laravel application validates the user as a licensee in NetLicensing and opens the area only if the role and the plan allow it. A user buys or extends a plan in the NetLicensing Shop and returns to the application.',
    [('User', 'member', False), ('Laravel application', 'boilerplate', False), ('NetLicensing', 'plans, features', True), ('NetLicensing Shop', 'buy, extend', False)],
    [dict(k='band', label='check on every request'),
     dict(k='msg', a=0, b=1, label='opens a paid area'),
     dict(k='msg', a=1, b=2, label='validate licensee', sub='email as customer number'),
     dict(k='msg', a=2, b=1, label='plan and features', sub='valid, end date, quotas', st='ret'),
     dict(k='self', a=1, label='role and plan both allow: area opens'),
     dict(k='band', label='buy or change a plan'),
     dict(k='msg', a=0, b=3, label='Buy or Extend', sub='from the membership page'),
     dict(k='msg', a=3, b=1, label='back to the application', st='ret'),
     dict(k='self', a=1, label='asks NetLicensing again, new plan counts', )], W=960))

FILES['starter-kits/wordpress-plugin-licensing'] = ('pluginpass-flow', sequence(
    'pluginpass-flow', 'PluginPass validates a WordPress plugin or theme in NetLicensing',
    'Your plugin or theme calls validate() in PluginPass; PluginPass validates the WordPress site as a licensee in NetLicensing and returns true or false. If the site is not licensed, open_shop() sends the customer to the NetLicensing Shop.',
    [('Your plugin or theme', 'on the customer site', False), ('PluginPass', 'WordPress plugin', False), ('NetLicensing', 'product, licensee', True)],
    [dict(k='msg', a=0, b=1, label='validate( module )'),
     dict(k='msg', a=1, b=2, label='validate licensee', sub='site URL as customer number'),
     dict(k='msg', a=2, b=1, label='valid, licensing model, expiry', st='ret'),
     dict(k='msg', a=1, b=0, label='true or false', st='ret'),
     dict(k='band', label='not licensed'),
     dict(k='msg', a=0, b=1, label='open_shop()'),
     dict(k='self', a=1, label='sends the customer to the NetLicensing Shop', st='acc')], W=900))


# netlicensing-mcp architecture (vertical)
W, H = 560, 468
s = head('mcp-architecture', W, H, 'NetLicensing MCP architecture',
         'An AI client talks MCP over stdio or Streamable HTTP to the NetLicensing MCP server, which applies redaction, delete confirmation and a demo-mode guard before calling the NetLicensing REST API over HTTPS with an API key.')
cxm = 280
s += (f'<line class="call" x1="{cxm}" y1="104" x2="{cxm}" y2="176" marker-end="url(#mcp-architecture-ac)"/>'
      f'<line class="call" x1="{cxm}" y1="288" x2="{cxm}" y2="360" marker-end="url(#mcp-architecture-ac)"/>')
s += ('<text class="lab mono" x="300" y="136">MCP over stdio (local)</text>'
      '<text class="lab mono" x="300" y="152">or Streamable HTTP (remote)</text>'
      '<text class="lab mono" x="300" y="320">HTTPS</text>'
      '<text class="sub mono" x="300" y="336">API key authentication</text>')
s += box(60, 32, 440, 72, 'AI client', ['Claude Desktop, VS Code / Copilot, JetBrains, custom agent'])
s += box(60, 176, 440, 112, 'NetLicensing MCP server', [], True).replace('</text>', '</text>', 1)
chips = ['redaction', 'delete confirmation', 'demo-mode guard']
x = 80
for c in chips:
    w = int(tw(c, 10) + 20)
    s += (f'<rect x="{x}" y="244" width="{w}" height="24" rx="2" fill="var(--node)" stroke="var(--accent)" stroke-width="1"/>'
          f'<text class="sub mono" x="{x+w//2}" y="260" text-anchor="middle" style="fill:var(--accent-ink)">{c}</text>')
    x += w + 12
s += box(60, 360, 440, 72, 'NetLicensing REST API', ['go.netlicensing.io, or your own base URL'])
s += '</svg>\n'
FILES['netlicensing-mcp/index'] = ('mcp-architecture', s)



# ======================= core-docs diagrams =======================
CORE = {}

def rbox(x, y, w, h, name, sub=None, foc=False, badge=None):
    s = f'<rect class="{"node-f" if foc else "node"}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'
    if sub:
        s += f'<text class="name sans" x="{x+w//2}" y="{y+h//2-2}" text-anchor="middle">{esc(name)}</text>'
        s += f'<text class="sub mono" x="{x+w//2}" y="{y+h//2+14}" text-anchor="middle">{esc(sub)}</text>'
    else:
        s += f'<text class="name sans" x="{x+w//2}" y="{y+h//2+5}" text-anchor="middle">{esc(name)}</text>'
    if badge:
        s += (f'<circle cx="{x+14}" cy="{y}" r="10" fill="var(--ink)"/>'
              f'<text x="{x+14}" y="{y+4}" text-anchor="middle" class="mono" style="font-size:11px;font-weight:700;fill:var(--bg)">{badge}</text>')
    return s

def card(x, y, t, anchor='start'):
    return f'<text class="sub mono" x="{x}" y="{y}" text-anchor="{anchor}" style="font-size:11px;fill:var(--muted)">{esc(t)}</text>'

# ---- object model (ER) ----
W, H = 940, 500
BW, BH = 156, 56
C = [40, 272, 504, 736]; R = [40, 160, 280, 400]
slug = 'object-model'
s = head(slug, W, H, 'NetLicensing object model',
         'Entity relationships: a vendor has products and transactions; a product has product modules, each using one licensing model, and licensees; license templates belong to a module and licenses are cloned from them for a licensee; transactions record the licenses obtained.')
nodes = {
 'Vendor': (0, 0, 'licensor', False), 'Product': (1, 0, "vendor's product", False),
 'Product Module': (2, 0, 'one licensing model each', False), 'Licensing Model': (3, 0, 'rules and algorithms', False),
 'License Template': (2, 1, 'item, price, amount', False), 'Licensee': (1, 2, 'usually an end customer', False),
 'License': (2, 2, 'cloned from a template', True), 'Transaction': (0, 3, 'licenses obtained', False)}
pos = {k: (C[v[0]], R[v[1]]) for k, v in nodes.items()}
def cx(k): return pos[k][0] + BW // 2
L = []
# horizontal edges at row centres
def hedge(a, b, ca, cb, row):
    y = R[row] + BH // 2
    x1 = pos[a][0] + BW; x2 = pos[b][0]
    return (f'<line class="call" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>'
            + card(x1 + 6, y - 8, ca) + card(x2 - 6, y - 8, cb, 'end'))
def vedge(a, b, ca, cb):
    x = cx(a); y1 = pos[a][1] + BH; y2 = pos[b][1]
    return (f'<line class="call" x1="{x}" y1="{y1}" x2="{x}" y2="{y2}"/>'
            + card(x + 8, y1 + 16, ca) + card(x + 8, y2 - 8, cb))
L.append(hedge('Vendor', 'Product', '1', '0..*', 0))
L.append(hedge('Product', 'Product Module', '1', '0..*', 0))
L.append(hedge('Product Module', 'Licensing Model', '0..*', '1', 0))
L.append(vedge('Vendor', 'Transaction', '1', '0..*'))
L.append(vedge('Product', 'Licensee', '1', '0..*'))
L.append(vedge('Product Module', 'License Template', '1', '0..*'))
L.append(vedge('License Template', 'License', '1', '0..*'))
L.append(hedge('Licensee', 'License', '1', '0..*', 2))
# transaction -> license (elbow)
ty = R[3] + BH // 2; lx = cx('License'); ly = R[2] + BH
L.append(f'<path class="call" d="M{pos["Transaction"][0]+BW} {ty} H{lx-8} q8 0 8 -8 V{ly}"/>')
L.append(card(pos['Transaction'][0] + BW + 6, ty - 8, '0..*'))
L.append(card(lx + 8, ly + 16, '0..*'))
s += '\n'.join(L)
areas = []
for k, (ci, ri, sub, foc) in nodes.items():
    x, y = pos[k]
    s += rbox(x, y, BW, BH, k, sub, foc)
    areas.append((k, x, y, x + BW, y + BH))
s += '</svg>\n'
CORE['object-model'] = s
CORE['_object_areas'] = areas

# ---- offline validation TTL flowchart ----
W, H = 520, 764
slug = 'faq-offline-validation-ttl'
s = head(slug, W, H, 'Offline validation using TTL',
         'Flow: read the cached validation response; if there is no cache file or it has expired, send a validation request and cache the successful response; then verify entitlements.')
cxm = 260
def vline(y1, y2, mk='ac'):
    return f'<line class="call" x1="{cxm}" y1="{y1}" x2="{cxm}" y2="{y2}" marker-end="url(#{slug}-{mk})"/>'
def circ(cy, filled):
    return f'<circle cx="{cxm}" cy="{cy}" r="12" fill="{"var(--ink)" if filled else "var(--bg)"}" stroke="var(--ink)" stroke-width="1.5"/>' + (f'<circle cx="{cxm}" cy="{cy}" r="6" fill="var(--ink)"/>' if not filled else '')
def dia(cy, t):
    pts = f'{cxm},{cy-36} {cxm+112},{cy} {cxm},{cy+36} {cxm-112},{cy}'
    return f'<polygon class="node" points="{pts}"/><text class="name sans" x="{cxm}" y="{cy+5}" text-anchor="middle">{esc(t)}</text>'
body = ''
body += vline(48, 68) + vline(108, 140) + vline(180, 214) + vline(286, 318) + vline(358, 392) + vline(464, 500) + vline(540, 572) + vline(612, 644) + vline(684, 712)
# branches
body += f'<path class="call" d="M{cxm-112} 250 H68 q-8 0 -8 8 V512 q0 8 8 8 H156" marker-end="url(#{slug}-ac)"/>'
body += f'<path class="call" d="M{cxm+112} 428 H452 q8 0 8 8 V656 q0 8 -8 8 H364" marker-end="url(#{slug}-ac)"/>'
body += '<text class="lab mono" x="76" y="242">no</text><text class="lab mono" x="380" y="420">no</text>'
body += f'<text class="lab mono" x="{cxm+10}" y="306">yes</text><text class="lab mono" x="{cxm+10}" y="486">yes</text>'
body += circ(36, True) + rbox(160, 68, 200, 40, 'Use product feature') + rbox(160, 140, 200, 40, 'Read cached response')
body += dia(250, 'Cache file found') + rbox(160, 318, 200, 40, 'Parse cached response') + dia(428, 'Cache expired')
body += rbox(160, 500, 200, 40, 'Send validation request', foc=True) + rbox(160, 572, 200, 40, 'Cache successful response')
body += rbox(160, 644, 200, 40, 'Verify entitlements') + circ(724, False)
s += body + '</svg>\n'
CORE['faq-offline-validation-ttl'] = s

# ---- overview swimlane ----
W, H = 880, 548
slug = 'netlicensing-overview'
s = head(slug, W, H, 'NetLicensing overview',
         'Swimlane: the vendor plans a product, configures it in the NetLicensing management console and integrates the API; at runtime the delivered product validates licenses through the NetLicensing API and sends customers to the NetLicensing Shop to acquire licenses.')
s += f'<line class="hd" style="stroke-dasharray:none" x1="20" y1="48" x2="{W-20}" y2="48"/><line class="hd" style="stroke-dasharray:none" x1="300" y1="16" x2="300" y2="{H-16}"/><line class="hd" style="stroke-dasharray:none" x1="580" y1="16" x2="580" y2="{H-16}"/>'
for x, t in ((160, 'Vendor'), (440, 'Licensee / end customer'), (720, 'NetLicensing')):
    s += f'<text class="name sans" x="{x}" y="36" text-anchor="middle">{t}</text>'
# operate zone
s += '<rect x="320" y="312" width="520" height="200" rx="8" fill="none" stroke="var(--muted)" stroke-width="1.4" stroke-dasharray="6 4"/>'
s += '<text class="eyebrow mono" x="336" y="502" style="font-weight:600;fill:var(--muted)">OPERATE</text>'
mk = lambda k: f'url(#{slug}-{k})'
arrows = (
 f'<line class="call" x1="260" y1="112" x2="616" y2="112" marker-end="{mk("ac")}"/>'                                  # configure
 f'<path class="call" d="M720 140 V216 q0 8 -8 8 H264" marker-end="{mk("ac")}"/>'                                      # integrate
 f'<path class="call" d="M160 252 V356 q0 8 8 8 H336" marker-end="{mk("ac")}"/>'                                       # deliver
 f'<line class="ret" x1="540" y1="364" x2="616" y2="364" marker-end="{mk("ac")}"/>'                                    # validate
 f'<path class="call" d="M440 392 V452 q0 8 8 8 H616" marker-end="{mk("ac")}" marker-start="{mk("ac")}"/>'           # acquire
 f'<line class="call" x1="720" y1="392" x2="720" y2="432" marker-end="{mk("ac")}" marker-start="{mk("ac")}"/>')
s += arrows
def mlab(cx_, y, t, w=None):
    w = tw(t, 11) + 12
    return (f'<rect class="mask" x="{cx_-w/2:.0f}" y="{y-16}" width="{w:.0f}" height="16"/>'
            f'<text class="lab mono" x="{cx_}" y="{y-4}" text-anchor="middle">{t}</text>')
s += mlab(438, 112 - 8, 'configure') + mlab(488, 224 - 8, 'integrate') + mlab(252, 364 - 8, 'deliver') + mlab(578, 364 - 8, 'validate') + mlab(532, 460 - 8, 'acquire licenses')
s += rbox(60, 84, 200, 56, 'Product', 'Plan', badge='1')
s += rbox(620, 84, 200, 56, 'Management Console', 'Setup', badge='2')
s += rbox(60, 196, 200, 56, 'Integration', 'REST API', badge='3')
s += rbox(340, 336, 200, 56, 'Product usage', 'Deliver', badge='A')
s += rbox(620, 336, 200, 56, 'NetLicensing API', 'Validate', foc=True, badge='B')
s += rbox(620, 432, 200, 56, 'NetLicensing Shop', 'Acquire licenses', badge='C')
s += '</svg>\n'
CORE['netlicensing-overview'] = s



# ======================= guide diagrams =======================
GUIDE = {}

def lbox(x, y, w, h, name, subs=(), foc=False, dashed=False):
    cls = 'node-f' if foc else 'node'
    extra = ' stroke-dasharray="5 4"' if dashed else ''
    s = f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"{extra}/>'
    ty = y + 24
    s += f'<text class="name sans" x="{x+w//2}" y="{ty}" text-anchor="middle">{esc(name)}</text>'
    for i, u in enumerate(subs):
        assert len(u) * 6.2 < w - 12, (name, u)
        s += f'<text class="sub mono" x="{x+w//2}" y="{ty+18+i*14}" text-anchor="middle">{esc(u)}</text>'
    return s

# ---- software-licensing-api: runtime sequence ----
GUIDE['software-licensing-api-runtime'] = sequence(
    'software-licensing-api-runtime', 'Licensing API runtime flow',
    'The application validates the licensee and caches the result until its ttl; when a license is needed it requests a shop token, opens the shop URL, and the next validation shows the new license.',
    [('Your application', 'your code', False), ('NetLicensing API', 'validation, shop tokens', True), ('NetLicensing Shop', 'customer buys', False)],
    [dict(k='self', a=0, label='work out licensee number'),
     dict(k='msg', a=0, b=1, label='validate', sub='licensee number + model parameters', st='acc'),
     dict(k='self', a=1, label='check licenses per module'),
     dict(k='msg', a=1, b=0, label='results + ttl', st='ret'),
     dict(k='self', a=0, label='cache result, set features'),
     dict(k='band', label='new or renewed license needed'),
     dict(k='msg', a=0, b=1, label='create shop token'),
     dict(k='msg', a=1, b=0, label='shopURL', st='ret'),
     dict(k='msg', a=0, b=2, label='open shopURL', sub='customer buys a license'),
     dict(k='msg', a=0, b=1, label='validate', sub='shows the new license')], W=920)

# ---- shared flowchart helpers ----
def f_circ(cx_, cy, filled):
    s = f'<circle cx="{cx_}" cy="{cy}" r="12" fill="{"var(--ink)" if filled else "var(--bg)"}" stroke="var(--ink)" stroke-width="1.5"/>'
    return s if filled else s + f'<circle cx="{cx_}" cy="{cy}" r="6" fill="var(--ink)"/>'

def f_dia(cx_, cy, t, hw=120):
    return (f'<polygon class="node" points="{cx_},{cy-36} {cx_+hw},{cy} {cx_},{cy+36} {cx_-hw},{cy}"/>'
            f'<text class="name sans" x="{cx_}" y="{cy+5}" text-anchor="middle">{esc(t)}</text>')

def f_v(slug, x, y1, y2, cls='call'):
    return f'<line class="{cls}" x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" marker-end="url(#{slug}-ac)"/>'

# ---- saas-licensing: request flow ----
slug = 'saas-request-flow'
W, H, cxm = 640, 568, 320
s = head(slug, W, H, 'SaaS request flow with cached entitlements',
         'On sign-in the back end looks up the cached validation result for the tenant; if it is missing or its ttl has passed it calls validate and caches the result, then passes the entitlements to the application. An upgrade discards the cached result.')
body = ''.join(f_v(slug, cxm, a, b) for a, b in ((48, 68), (108, 140), (180, 214), (286, 318), (358, 390), (430, 462), (502, 530)))
body += f'<path class="call" d="M{cxm+120} 250 H516 q8 0 8 8 V474 q0 8 -8 8 H{cxm+124}" marker-end="url(#{slug}-ac)"/>'
body += f'<line class="ret" x1="160" y1="160" x2="196" y2="160" marker-end="url(#{slug}-ac)"/>'
body += f'<text class="lab mono" x="{cxm+10}" y="306">no</text><text class="lab mono" x="{cxm+150}" y="242">yes</text>'
body += f_circ(cxm, 36, True) + lbox(200, 68, 240, 40, 'User signs in') + lbox(200, 140, 240, 40, 'Look up cached result')
body += f_dia(cxm, 250, 'Cached and ttl valid?')
body += lbox(200, 318, 240, 40, 'Call validate with tenant ID', foc=True) + lbox(200, 390, 240, 40, 'Cache result until ttl')
body += lbox(200, 462, 240, 40, 'Pass entitlements to the app') + f_circ(cxm, 542, False)
body += lbox(16, 128, 144, 64, 'On tenant upgrade', ['discard the', 'cached result'], dashed=True)
GUIDE[slug] = s + body + '</svg>\n'
TEXT[slug] = ['User signs in; your back end knows the tenant ID.',
              'Look up the cached validation result for the tenant.',
              'Is there a cached result whose ttl is still valid? If yes, go to step 6.',
              'If no: call validate with the tenant ID (plus productNumber if tenants are created automatically on first validation).',
              'Cache the result until its ttl.',
              'Pass the plan, features and limits to the rest of the application, for example as an entitlements object in the session.',
              ('h', 'On a tenant upgrade'),
              'Discard the tenant’s cached result so the next request sees the new plan.']

# ---- license-lifecycle: state diagram ----
slug = 'license-lifecycle'
W, H = 960, 380
bw, bh = 148, 72
cols = [40 + 180 * i for i in range(5)]
cc = [c + bw // 2 for c in cols]
ym, yx = 188, 36
s = head(slug, W, H, 'License lifecycle states',
         'A customer is created, optionally gets a trial, becomes active after a purchase, moves through expiring to expired, and returns to active on renewal; an active license can be suspended and resumed, transferred, or disabled.')
body = '<text class="eyebrow mono" x="40" y="64">OFF THE MAIN PATH</text>'
mid = ym + bh // 2
for i in range(4):
    body += f'<line class="call" x1="{cols[i]+bw+3}" y1="{mid}" x2="{cols[i+1]-3}" y2="{mid}" marker-end="url(#{slug}-ac)"/>'
a_, e_, x_ = cc[2], cc[3], cc[4]   # Active, Expiring, Expired centres
# renewals (below)
body += f'<path class="call" d="M{e_} {ym+bh} V{ym+bh+20} q0 8 -8 8 H{a_+24+8} q-8 0 -8 -8 V{ym+bh+4}" marker-end="url(#{slug}-ac)"/>'
body += f'<path class="call" d="M{x_} {ym+bh} V{ym+bh+56} q0 8 -8 8 H{a_-24+8} q-8 0 -8 -8 V{ym+bh+4}" marker-end="url(#{slug}-ac)"/>'
body += f'<rect class="mask" x="{(a_+24+e_)//2-48}" y="{ym+bh+36}" width="96" height="16"/><text class="lab mono" x="{(a_+24+e_)//2}" y="{ym+bh+48}" text-anchor="middle">early renewal</text>'
body += f'<rect class="mask" x="{(a_-24+x_)//2-30}" y="{ym+bh+72}" width="60" height="16"/><text class="lab mono" x="{(a_-24+x_)//2}" y="{ym+bh+84}" text-anchor="middle">renewal</text>'
# exceptions (above Active)
susp_c = cc[1]
body += f'<path class="call" d="M{a_-32} {ym} V156 q0 -8 -8 -8 H{susp_c+8} q-8 0 -8 -8 V{yx+bh+4}" marker-end="url(#{slug}-ac)" marker-start="url(#{slug}-ac)"/>'
body += f_v(slug, a_, ym, yx + bh + 4)
body += f'<path class="call" d="M{a_+32} {ym} V156 q0 -8 8 -8 H{e_-8} q8 0 8 -8 V{yx+bh+4}" marker-end="url(#{slug}-ac)"/>'
nodes = [(0, ym, 'Customer created', ['LICENSEE_CREATED'], False, False),
         (1, ym, 'Trial', ['auto license, price 0', 'optional'], False, True),
         (2, ym, 'Active', ['after purchase', 'valid until ttl'], True, False),
         (3, ym, 'Expiring', ['warning level YELLOW'], False, False),
         (4, ym, 'Expired', ['valid=false', 'grace period optional'], False, False),
         (1, yx, 'Suspended', ['license active=false', 'can be resumed'], False, False),
         (2, yx, 'Transferred', ['licenses move to', 'another licensee'], False, False),
         (3, yx, 'Disabled', ['licensee active=false', 'or deleted'], False, False)]
for ci, y, name, subs, foc, dsh in nodes:
    body += lbox(cols[ci], y, bw, bh, name, subs, foc, dsh)
GUIDE[slug] = s + body + '</svg>\n'
TEXT[slug] = [('h', 'Main path'),
              'Customer created (LICENSEE_CREATED).',
              'Trial, optional: an automatic license with price 0 is assigned on first validation.',
              'Active: after a purchase; validation grants use and the result is cached until its ttl.',
              'Expiring: the warning level turns YELLOW.',
              'Expired: validation returns valid=false once the period ends; a grace period can buy some time.',
              'Renewal: from Expiring (early renewal) or Expired, a renewal returns the license to Active.',
              ('h', 'Off the main path, from Active'),
              'Suspended: the license is set to active=false and is left out of validation; it can be switched back on.',
              'Transferred: licenses move from a licensee marked for transfer to another licensee.',
              'Disabled: the licensee is set to active=false (no new licenses), its licenses are deactivated, or it is deleted.']

# ======================= text versions for hand-drawn diagrams =======================
TEXT.update({
 'integrations-overview': [
    'Sell: a shop, billing platform or cloud marketplace sends a webhook to your receiver, which creates, extends or deactivates licenses in NetLicensing.',
    'Notify: NetLicensing sends webhook notifications to CRM, Slack, Zapier, n8n and Logic Apps.',
    'Build: your product, back office, identity provider or AI agent calls NetLicensing through the REST API, client libraries or the MCP server.'],
 'marketplaces-flow': [
    'The buyer purchases in a marketplace (AWS, Microsoft or Google).',
    'The marketplace sends a notification to your service (SNS or EventBridge, webhook, or Pub/Sub).',
    'Your service resolves the buyer, approves the purchase and maps it to a plan.',
    'Your service creates a licensee and a license in NetLicensing.'],
 'billing-platforms-flow': [
    'The billing platform sends a webhook for each sale, renewal or cancellation.',
    'Your receiver verifies the request, maps the event and calls the NetLicensing REST API.',
    'NetLicensing creates or changes the licensee and the license.'],
 'identity-flow': [
    'The user signs in at the identity provider.',
    'While it builds the token, the identity provider calls your service through a hook.',
    'Your service validates the licensee in NetLicensing and adds the license claims to the token.'],
 'mcp-architecture': [
    'The AI client (Claude Desktop, VS Code / Copilot, JetBrains or a custom agent) talks MCP over stdio (local) or Streamable HTTP (remote) to the NetLicensing MCP server.',
    'The MCP server applies redaction, delete confirmation and a demo-mode guard.',
    'It calls the NetLicensing REST API (go.netlicensing.io, or your own base URL) over HTTPS with API key authentication.'],
 'object-model': [
    'Vendor 1 — 0..* Product',
    'Vendor 1 — 0..* Transaction',
    'Product 1 — 0..* Product Module',
    'Product 1 — 0..* Licensee',
    'Licensing Model 1 — 0..* Product Module',
    'Product Module 1 — 0..* License Template',
    'License Template 1 — 0..* License',
    'Licensee 1 — 0..* License',
    'Transaction 0..* — 0..* License'],
 'faq-offline-validation-ttl': [
    'Use a product feature.',
    'Read the cached response.',
    'Cache file found? If no, go to step 6.',
    'If yes, parse the cached response.',
    'Cache expired? If no, go to step 8. If yes, continue.',
    'Send a validation request.',
    'Cache the successful response.',
    'Verify the entitlements.'],
 'netlicensing-overview': [
    ('h', 'Integration tasks (vendor)'),
    '1. Product: plan your licensing needs.',
    '2. Management Console: set up the licensing configuration (configure).',
    '3. Integration: integrate the NetLicensing REST API into your product.',
    ('h', 'Operation'),
    'A. Product usage: deliver the product to the customer.',
    'B. NetLicensing API: the product validates the customer’s licenses.',
    'C. NetLicensing Shop: the customer acquires licenses there; the Shop and the API exchange the results.'],
})

# ======================= registry and output =======================
PAGES = {  # slug -> (page, images subfolder)
 'object-model': ('docs/object-model.md', ''),
 'faq-offline-validation-ttl': ('docs/faq/faq-offline-validation-ttl.md', ''),
 'netlicensing-overview': ('docs/overview.md', ''),
 'software-licensing-api-runtime': ('docs/guides/software-licensing-api.md', ''),
 'saas-request-flow': ('docs/guides/saas-licensing.md', ''),
 'license-lifecycle': ('docs/guides/license-lifecycle.md', ''),
 'fastspring-later-flow': ('docs/integrations/billing-platforms/fastspring.md', 'integrations/'),
}
REG = []   # (slug, svg, page, subfolder)
for k, (slug, svg) in FILES.items():
    page = 'docs/netlicensing-mcp/index.md' if k == 'netlicensing-mcp/index' else f'docs/integrations/{k}.md'
    REG.append((slug, svg, page, 'integrations/'))
REG.append((FASTSPRING_LATER[0], FASTSPRING_LATER[1], PAGES['fastspring-later-flow'][0], 'integrations/'))
for slug, svg in list(CORE.items()) + list(GUIDE.items()):
    if slug.startswith('_'):
        continue
    REG.append((slug, svg, PAGES[slug][0], PAGES[slug][1]))


# Inline styles, so the look does not depend on the remote theme's CSS: small text, a visible
# expand cue (summary keeps its native marker via display:list-item), and space before and after.
DETAILS_STYLE = 'font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;'
SUMMARY_STYLE = 'display: list-item; cursor: pointer; margin-bottom: 0.5rem;'


def text_block(slug):
    items = TEXT[slug]
    out, n, open_ol = [], 0, False
    for it in items:
        if isinstance(it, tuple):
            if open_ol:
                out.append('</ol>'); open_ol = False
            out.append(f'<p><strong>{html.escape(it[1])}</strong></p>')
            continue
        if not open_ol:
            out.append(f'<ol start="{n+1}">' if n else '<ol>'); open_ol = True
        out.append(f'<li>{html.escape(it)}</li>'); n += 1
    if open_ol:
        out.append('</ol>')
    body = '\n'.join(out)
    return (f'<!-- diagram-text:{slug} -->\n<details style="{DETAILS_STYLE}">\n<summary style="{SUMMARY_STYLE}">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>\n{body}\n</details>\n'
            f'<!-- /diagram-text:{slug} -->\n')


def update_page(path, slug, sub):
    full = os.path.join(ROOT, path)
    t = open(full).read()
    block = text_block(slug)
    pat = re.compile(rf'<!-- diagram-text:{re.escape(slug)} -->.*?<!-- /diagram-text:{re.escape(slug)} -->\n', re.S)
    if pat.search(t):
        t = pat.sub(lambda m: block, t)
    else:
        i = t.rfind(f'{slug}.svg')
        if i < 0:
            print('  no image for', slug, 'in', path); return
        close = '</map>\n' if slug == 'object-model' else '</a>\n'
        j = t.index(close, i) + len(close)
        t = t[:j] + '\n' + block + t[j:]
    open(full, 'w').write(t)


for slug, svg, page, sub in REG:
    d = os.path.join(IMG, sub.rstrip('/')) if sub else IMG
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, slug + '.svg'), 'w').write(svg)
    if WRITE_MD:
        update_page(page, slug, sub)
print(len(REG), 'diagrams written' + (', page text versions refreshed' if WRITE_MD else ''))
