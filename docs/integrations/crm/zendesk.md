---
layout: default
title: "Zendesk Licensing Integration"
nav_title: "Zendesk"
parent: CRM and Sales
grand_parent: Integrations
nav_order: 40
description: "Show a customer's NetLicensing status in Zendesk: a trigger webhook validates the customer and adds an internal note, and notifications update organization fields."
permalink: zendesk
last_modified_at: 2026-11-20
---

{{ page.title }}
================

In short: support agents see a customer's license status without leaving Zendesk. A **trigger** sends a **webhook** when a ticket is created, your receiver validates the customer in NetLicensing and adds the result to the ticket as an **internal note**. In the other direction, NetLicensing **notifications** can update **custom organization fields**, so the status sits on the organization record.

[Zendesk](https://www.zendesk.com){:target="_blank"}{:rel="noopener nofollow"} has no NetLicensing app. For the sales side, see [HubSpot](hubspot), [Pipedrive](pipedrive) and [Zoho CRM](zoho-crm).

## What Zendesk sends

A Zendesk webhook sends an HTTP request to your URL. There are two ways to connect it: subscribe it to Zendesk events (organization, user, help center and community activity), or connect it to a **trigger or automation** (ticket activity). A webhook cannot do both, and you cannot change the connection method afterwards. This guide uses a trigger.

Create the webhook in *Admin Center > Apps and integrations > Webhooks > Webhooks > Create webhook*, choose *Trigger or automation*, then give it a name, the endpoint URL, the request method (`POST`) and the format (`JSON`). You must be an admin or an agent in a custom role with permission to create webhooks. Trial accounts are limited to 10 webhooks and 60 invocations per minute.

Connect it to a trigger in *Admin Center > Objects and rules > Business rules > Triggers*: create or edit a trigger, choose the condition for "ticket created", and add the action **Notify webhook** with your webhook and a JSON payload. The payload (up to 16,000 characters) can contain placeholders, which Zendesk replaces with ticket data. Three placeholders are enough here:

| Placeholder | Value |
|-------------|-------|
| `{% raw %}{{ticket.id}}{% endraw %}` | The ticket id |
| `{% raw %}{{ticket.requester.email}}{% endraw %}` | The requester's email address |
| `{% raw %}{{ticket.organization.external_id}}{% endraw %}` | The external id of the requester's organization |

Zendesk's own documentation shows the payload as a JSON string, so a payload of `{% raw %}{"ticketId": "{{ticket.id}}", "email": "{{ticket.requester.email}}", "orgExternalId": "{{ticket.organization.external_id}}"}{% endraw %}` is what your receiver gets.

## Match Zendesk and NetLicensing

An organization in Zendesk has an optional `external_id`: "a unique external id to associate organizations to an external record" (case-insensitive). Set it to the NetLicensing licensee `number`. The trigger payload then carries the licensee number, and a customer without an organization can fall back to the requester's email, which you can use as a licensee `number` or an [alias](aliases). Use the platform's ids as numbers where you can ([IDs as numbers](billing-platforms#platform-ids)).

## Secure the call

- **Authentication.** The webhook can add API key, basic or bearer authentication to its requests. You can also add up to five custom headers on an HTTPS endpoint; do not put credentials in them.
- **Signature.** You can sign requests: create a signing secret for the webhook (the webhook's page in Admin Center shows it under *Reveal secret*). Zendesk then sends two headers, `X-Zendesk-Webhook-Signature` and `X-Zendesk-Webhook-Signature-Timestamp`. The signature is `base64(HMACSHA256(TIMESTAMP + BODY))`, computed with the secret over the timestamp followed by the raw request body. Compare it in constant time.
- **NetLicensing side.** Use an [API key](security#api-key-identification) with the role `ROLE_APIKEY_LICENSEE`, the lowest role that may validate, and send `dryRun=true` so the lookup changes nothing.

## Time, retries and failures

- **12 seconds.** Zendesk gives a webhook request 12 seconds. A request that times out is retried up to **five times**, so a slow receiver can add the same note several times. Keep the work short (the example allows 4 seconds per call), or answer at once and work in the background.
- **Retries on errors.** After a failed first attempt Zendesk retries up to three times when your server answers `409`. It also retries `429` and `503` when the answer carries a `retry-after` header of less than 60 seconds. Zendesk's documentation lists no retries for other error codes. Answer `2xx` when the work is done, and do not return `409` for a permanent problem.
- **Circuit breaker.** If 70% of a webhook's requests fail within five minutes, or it gets more than 1,000 error responses in five minutes, Zendesk pauses it for five seconds at a time (the breaker does not trigger below 100 requests in five minutes). Failed requests never deactivate the webhook.
- **No order.** Webhook jobs run independently, so Zendesk does not guarantee their order.

## Add the result to the ticket

Your receiver writes to Zendesk with the REST API. Comments are created by including a `comment` object when you update the ticket: `PUT /api/v2/tickets/{ticket_id}` with `{"ticket": {"comment": {"body": "...", "public": false}}}`. In the comment object, `public` is `true` for a public comment and `false` for an **internal note**, so agents see the result and customers do not.

Authenticate with an **OAuth access token** (`Authorization: Bearer ...`). Zendesk marks API tokens as deprecated and asks existing customers to migrate to OAuth access tokens.

## Show the status on the organization

You can also keep the status on the organization, so it appears for every ticket of that customer:

1. In Zendesk, an admin adds custom organization fields (for example a checkbox `netlicensing_valid` and a date `netlicensing_expires`) in Admin Center. Custom organization fields are visible to agents and admins only.
2. Create a [notification](notifications#creating-a-new-notification) in NetLicensing for `LICENSE_CREATED` and `WARNING_LEVEL_CHANGED`. The payload names the customer: `entities.License[0].licensee` for a license event and `entities.Licensee[0].number` for a warning-level event.
3. Your receiver validates the customer, finds the organization with `GET /api/v2/organizations/search?external_id=<licensee number>`, and updates it with `PUT /api/v2/organizations/{organization_id}`, putting the values into `organization_fields`.

## Example: the calls

<a href="assets/images/integrations/zendesk-flow.svg" class="imagelink" data-lightbox="zendesk-flow" data-title="Zendesk ticket trigger adds the license status as an internal note" data-alt="A Zendesk trigger sends a webhook when a ticket is created; your receiver validates the customer in NetLicensing and adds the result to the ticket as an internal note.">
  <img alt="A Zendesk trigger sends a webhook when a ticket is created; your receiver validates the customer in NetLicensing and adds the result to the ticket as an internal note." src="assets/images/integrations/zendesk-flow.svg" width="100%" />
</a>

<!-- diagram-text:zendesk-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>Zendesk → Your receiver: webhook (JSON, signed) (12 second timeout)</li>
<li>Your receiver: verify signature</li>
<li>Your receiver → NetLicensing: POST .../validate (dryRun=true)</li>
<li>NetLicensing → Your receiver: valid, expires</li>
<li>Your receiver → Zendesk: PUT /tickets/{id} (internal note: public false)</li>
</ol>
</details>
<!-- /diagram-text:zendesk-flow -->

The values below are illustrative. Code samples are Python, using only the standard library.

### 1. Zendesk calls your receiver

```http
POST /hooks/zendesk HTTP/1.1
Content-Type: application/json
X-Zendesk-Webhook-Signature: <base64 signature>
X-Zendesk-Webhook-Signature-Timestamp: 2026-11-20T10:00:00Z

{"ticketId": "42", "email": "jane@example.com", "orgExternalId": "acme"}
```

### 2. Your receiver checks the signature, validates and writes the note

```python
import base64, hashlib, hmac, json, os, urllib.error, urllib.parse, urllib.request

NLIC = "https://go.netlicensing.io/core/v2/rest"
ZENDESK = "https://example.zendesk.com"
MODULE = "MGZRTP4UR"  # the product module you sell


def request(method, url, headers, body=None):
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:   # Zendesk gives the webhook 12 seconds
            raw = resp.read()
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as err:
        return err.code, None


def signature_ok(headers, raw_body):
    """base64(HMAC-SHA256(timestamp + body)), as described in Zendesk's webhook guide."""
    secret = os.environ["ZENDESK_SIGNING_SECRET"].encode()
    timestamp = headers.get("X-Zendesk-Webhook-Signature-Timestamp", "").encode()
    expected = base64.b64encode(hmac.new(secret, timestamp + raw_body, hashlib.sha256).digest())
    return hmac.compare_digest(expected, headers.get("X-Zendesk-Webhook-Signature", "").encode())


def prop(node, name):
    return next((p["value"] for p in node.get("property", []) if p["name"] == name), None)


def validate(licensee_number):
    """Returns (valid, expires), or None if NetLicensing does not know the customer."""
    auth = base64.b64encode(f"apiKey:{os.environ['NETLICENSING_API_KEY']}".encode()).decode()
    status, data = request(
        "POST",
        f"{NLIC}/licensee/{urllib.parse.quote(licensee_number, safe='')}/validate",
        {"Authorization": f"Basic {auth}", "Accept": "application/json",
         "Content-Type": "application/x-www-form-urlencoded"},
        b"dryRun=true",
    )
    if status != 200:                    # an unknown licensee is HTTP 400 (NotFoundException)
        return None
    for item in (data.get("items") or {}).get("item", []):
        if prop(item, "productModuleNumber") == MODULE:
            valid = prop(item, "valid") == "true" or any(
                prop(l, "valid") == "true" for l in item.get("list", []))
            return valid, prop(item, "expires")
    return False, None


def add_internal_note(ticket_id, text):
    body = json.dumps({"ticket": {"comment": {"body": text, "public": False}}}).encode()
    return request(
        "PUT", f"{ZENDESK}/api/v2/tickets/{ticket_id}",
        {"Authorization": f"Bearer {os.environ['ZENDESK_OAUTH_TOKEN']}",
         "Content-Type": "application/json"},
        body,
    )[0]


def handle(headers, raw_body):
    """Returns the HTTP status to send back to Zendesk."""
    if not signature_ok(headers, raw_body):
        return 401
    p = json.loads(raw_body)
    number = p.get("orgExternalId") or p["email"]     # the organization's external id, else the email
    result = validate(number)
    if result is None:
        note = f"NetLicensing: no customer found for {number}."
    else:
        valid, expires = result
        note = f"NetLicensing: license {'valid' if valid else 'NOT valid'} for {number}"
        note += f", expires {expires}." if expires else "."
    return 200 if add_internal_note(p["ticketId"], note) == 200 else 502
```

We ran this code with stand-ins for the two HTTP services, using a real NetLicensing validation response. The signature code returns the same value as the Node.js example in Zendesk's guide. A request with a wrong signature gets `401`, a known customer produces the note "license valid", and an unknown customer produces "no customer found".

### 3. The NetLicensing call

```bash
export NETLICENSING_LICENSEE_KEY="YOUR_NETLICENSING_LICENSEE_KEY"
curl --user "apiKey:$NETLICENSING_LICENSEE_KEY" --header "Accept: application/json" \
  --data "dryRun=true" \
  https://go.netlicensing.io/core/v2/rest/licensee/acme/validate
```

The response has one `ProductModuleValidation` item per product module with a `valid` property (models such as Rental and Multi-feature also return `valid` per license or feature inside the item's `list`); time-based models add `expires`. A licensee that does not exist is answered with HTTP `400` and the message `NotFoundException`.

### 4. The Zendesk call

```bash
export ZENDESK_OAUTH_TOKEN="YOUR_ZENDESK_OAUTH_TOKEN"
curl --request PUT "https://example.zendesk.com/api/v2/tickets/42" \
  --header "Authorization: Bearer $ZENDESK_OAUTH_TOKEN" \
  --header "Content-Type: application/json" \
  --data '{ "ticket": { "comment": { "body": "NetLicensing: license valid for acme, expires 2027-11-20.", "public": false } } }'
```

### 5. Update the organization

```bash
export ZENDESK_OAUTH_TOKEN="YOUR_ZENDESK_OAUTH_TOKEN"
# Find the organization by the external id you set to the licensee number
curl "https://example.zendesk.com/api/v2/organizations/search?external_id=acme" \
  --header "Authorization: Bearer $ZENDESK_OAUTH_TOKEN"

# Write the status to the custom organization fields
curl --request PUT "https://example.zendesk.com/api/v2/organizations/35436" \
  --header "Authorization: Bearer $ZENDESK_OAUTH_TOKEN" \
  --header "Content-Type: application/json" \
  --data '{ "organization": { "organization_fields": { "netlicensing_valid": true, "netlicensing_expires": "2027-11-20" } } }'
```

## Sources

- [Zendesk: Creating and monitoring webhooks](https://developer.zendesk.com/documentation/webhooks/creating-and-monitoring-webhooks/){:target="_blank"}{:rel="noopener nofollow"} (connection methods, retries, circuit breaker)
- [Zendesk: Webhook security and authentication](https://developer.zendesk.com/documentation/webhooks/webhook-security-and-authentication/){:target="_blank"}{:rel="noopener nofollow"}
- [Zendesk: Verifying webhook authenticity](https://developer.zendesk.com/documentation/webhooks/verifying/){:target="_blank"}{:rel="noopener nofollow"}
- [Zendesk help: Creating webhooks to interact with third-party systems](https://support.zendesk.com/hc/en-us/articles/4408839108378-Creating-webhooks-to-interact-with-third-party-systems){:target="_blank"}{:rel="noopener nofollow"}
- [Zendesk help: Placeholder reference for business rules](https://support.zendesk.com/hc/en-us/articles/4408886858138-Placeholder-reference-for-business-rules){:target="_blank"}{:rel="noopener nofollow"}
- [Zendesk API: Tickets](https://developer.zendesk.com/api-reference/ticketing/tickets/tickets/){:target="_blank"}{:rel="noopener nofollow"}, [Ticket comments](https://developer.zendesk.com/api-reference/ticketing/tickets/ticket_comments/){:target="_blank"}{:rel="noopener nofollow"}, [Organizations](https://developer.zendesk.com/api-reference/ticketing/organizations/organizations/){:target="_blank"}{:rel="noopener nofollow"} and [Organization fields](https://developer.zendesk.com/api-reference/ticketing/organizations/organization_fields/){:target="_blank"}{:rel="noopener nofollow"}
- [Zendesk API: Security and authentication](https://developer.zendesk.com/api-reference/introduction/security-and-auth/){:target="_blank"}{:rel="noopener nofollow"}

---

You run this integration yourself; NetLicensing does not host a Zendesk connector. The Zendesk details on this page are based on the sources above, and the NetLicensing calls it relies on were tested against the live API. Zendesk changes its platform, so verify the details against the linked pages before you go live. Back to [CRM and Sales](crm-and-sales).
