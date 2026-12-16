---
layout: default
title: "n8n Integration"
nav_title: n8n
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 20
description: "The official, n8n-verified NetLicensing node: install it from the n8n nodes panel, add the API key credential, validate licenses and react to events."
permalink: n8n
last_modified_at: 2026-12-16
---

{{ page.title }}
================

[n8n](https://n8n.io){:target="_blank"}{:rel="noopener nofollow"} is a workflow automation tool that you can use as a service or self-host. Labs64 publishes and maintains the official NetLicensing node for it: [`@labs64/n8n-nodes-netlicensing`](https://www.npmjs.com/package/@labs64/n8n-nodes-netlicensing){:target="_blank"}{:rel="noopener nofollow"}, with the source on [GitHub](https://github.com/Labs64/n8n-nodes-netlicensing){:target="_blank"}{:rel="noopener"} under the MIT license.

The package contains two nodes:

| Node | What it does |
|------|--------------|
| **NetLicensing** | Validates licensees and manages products, product modules, license templates, licensees, licenses, bundles, tokens, transactions, notifications and payment methods. AI agents in n8n can use it as a tool. |
| **NetLicensing Trigger** | Starts a workflow when a licensee or license is created, a payment is processed or a warning level changes. |

## Install

### n8n Cloud

NetLicensing is a verified node, listed in n8n's integration directory:
[NetLicensing](https://n8n.io/integrations/netlicensing/){:target="_blank"}{:rel="noopener nofollow"} and
[NetLicensing Trigger](https://n8n.io/integrations/netlicensing-trigger/){:target="_blank"}{:rel="noopener nofollow"}. Nothing to download or type in:

1. Open a workflow and click **+** to open the nodes panel.
2. Search for **NetLicensing** and select the node with the verified badge, listed under **More from the community**.
3. Click **Install**, then add the node to your workflow.

Only the instance owner or an admin can install it; after that, everyone on the instance can use it. If the node does not appear, check that **Verified community nodes** is turned on in **Instance settings** in the n8n Cloud console. See [n8n's guide to verified nodes](https://docs.n8n.io/integrations/community-nodes/installation/verified-install/){:target="_blank"}{:rel="noopener nofollow"}.

### Self-hosted n8n

The same steps in the nodes panel work when verified nodes are enabled. To install by package name instead, open **Settings > Community Nodes > Install** and enter:

```
@labs64/n8n-nodes-netlicensing
```

Installing a package by name needs a self-hosted n8n; see [n8n's installation guide](https://docs.n8n.io/integrations/community-nodes/installation/){:target="_blank"}{:rel="noopener nofollow"}. If you cannot install community nodes at all, use the [generic nodes](#without-the-netlicensing-node).

## Create the credential

1. In the Management Console, open *Settings / API Access* and create an [API key](security#api-key-identification).
2. In n8n, create a **NetLicensing API** credential, enter the key in **API Key** and click **Test**.

Leave **Base URL** as it is, unless you use a dedicated, Enterprise or Agent endpoint.

Give each workflow the lowest role that covers it:

| Role | Enough for |
|------|------------|
| `ROLE_APIKEY_LICENSEE` | validation, license transfer and shop links |
| `ROLE_APIKEY_ANALYTICS` | also reading products, licensees, licenses and other entities |
| `ROLE_APIKEY_OPERATION` | also changing licensees and licenses |
| `ROLE_APIKEY_MAINTENANCE` | also changing products, modules and templates |
| `ROLE_APIKEY_ADMIN` | everything, including notifications: required by **NetLicensing Trigger** |

## Check a license

1. Add the **NetLicensing** node to a workflow.
2. Set **Resource** to `Licensee` and **Operation** to `Validate`.
3. Enter your customer's number in **Licensee Number**. To have unknown customers created, add **Options > Product Name or ID**.

The node returns one entry per product module:

```json
{
  "validations": {
    "M001": { "productModuleNumber": "M001", "valid": true }
  },
  "ttl": "2026-12-13T00:00:00.000Z"
}
```

Route on {% raw %}`{{ $json.validations.M001.valid }}`{% endraw %} with an **IF** node. Which other fields a module returns depends on its [licensing model](licensing-models). Floating, Node-Locked and Pay-per-Use also need input, which you add under **Module Parameters**.

## React to NetLicensing events

1. Add the **NetLicensing Trigger** node, select a credential with the Admin role and choose the **Events**.
2. Activate the workflow. The node registers the webhook in NetLicensing for you, and deactivating the workflow removes it.

NetLicensing calls only HTTPS addresses with a public certificate. If n8n runs locally or behind a proxy, set its `WEBHOOK_URL` to the public address.

The node outputs the event name in `event` and the [notification payload](notifications#payload-structure) in `body`, for example {% raw %}`{{ $json.body.entities.License[0].licensee }}`{% endraw %}. A notification may arrive twice or not at all, so make steps that create or charge something safe to repeat.

The webhook address carries a secret that the node generates, so don't register the notification by hand.

## Common tasks

| To | Resource and operation |
|----|------------------------|
| sell a license after a payment | License > Create |
| let a customer buy or renew | Token > Create, type `Shop`; send the returned `shopURL` |
| block a customer | Licensee > Deactivate |
| revoke one license | License > Deactivate |
| give access back | Licensee or License > Activate |
| list a customer's licenses | License > Get Many, filtered by licensee |

To make **License > Create** safe to repeat, set **Number** to an ID from your source, such as the payment ID: a second attempt fails instead of creating another license.

## Example workflows

Six importable workflows lead from an empty account to a working license flow. Download a file, then choose **Import from File** in n8n. They use [data tables](https://docs.n8n.io/data/data-tables/){:target="_blank"}{:rel="noopener nofollow"} and create real entities in your account, prefixed `nlic_`. Run 01, 02 and 03 in that order first.

| Workflow | What it shows |
|----------|---------------|
| [01 Set up a demo shop](https://github.com/Labs64/n8n-nodes-netlicensing/blob/master/examples/01_setup_demo_shop.json){:target="_blank"}{:rel="noopener"} | Creates a product, a module and a license template |
| [02 Sell a license](https://github.com/Labs64/n8n-nodes-netlicensing/blob/master/examples/02_sell_a_license.json){:target="_blank"}{:rel="noopener"} | An order form creates the customer and gives them a license |
| [03 Check a license](https://github.com/Labs64/n8n-nodes-netlicensing/blob/master/examples/03_check_a_license.json){:target="_blank"}{:rel="noopener"} | Asks whether a customer may use the product |
| [04 Block after a refund](https://github.com/Labs64/n8n-nodes-netlicensing/blob/master/examples/04_block_after_refund.json){:target="_blank"}{:rel="noopener"} | Takes access away and gives it back |
| [05 Remind before expiry](https://github.com/Labs64/n8n-nodes-netlicensing/blob/master/examples/05_remind_before_expiry.json){:target="_blank"}{:rel="noopener"} | A daily run that prepares renewal reminders |
| [06 React to events](https://github.com/Labs64/n8n-nodes-netlicensing/blob/master/examples/06_react_to_events.json){:target="_blank"}{:rel="noopener"} | Starts on a new licensee or license; needs a public HTTPS address |

The forms in 02 to 04 also need an n8n *Basic Auth* credential. The [README](https://github.com/Labs64/n8n-nodes-netlicensing#examples){:target="_blank"}{:rel="noopener"} has the full setup.

## Without the NetLicensing node

Where you can't install community nodes, the generic **Webhook** and **HTTP Request** nodes cover both directions.

**Receive events.** Add a *Webhook* node with the method `POST`, then [create a notification](notifications#creating-a-new-notification) of type `WEBHOOK` that points to its *Production URL*. Set *Respond: Immediately*. NetLicensing notifications can't send authentication headers, so keep the random path secret and check the event data before you act on it. The event name is at `body.entities.Event[0].name`.

**Call the API.** In an *HTTP Request* node, use *Generic credential type*, *Basic Auth*, with the user name `apiKey` and your API key as the password. Send `POST` bodies as *Form URLencoded* and add the header `Accept: application/json`. See the [REST API](restful-api) for every operation.

<a href="assets/images/integrations/n8n-flow.svg" class="imagelink" data-lightbox="n8n-flow" data-title="NetLicensing notification to an automation tool" data-alt="NetLicensing posts a notification to a webhook trigger; the automation tool filters and maps it, then calls another app or the NetLicensing API.">
  <img alt="NetLicensing posts a notification to a webhook trigger; the automation tool filters and maps it, then calls another app or the NetLicensing API." src="assets/images/integrations/n8n-flow.svg" width="100%" />
</a>

<!-- diagram-text:n8n-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>NetLicensing → Automation tool: notification (POST) (trigger: webhook)</li>
<li>Automation tool: steps: filter, map</li>
<li>Automation tool → Other apps / NetLicensing: action: HTTP request (e.g. POST /license)</li>
</ol>
</details>
<!-- /diagram-text:n8n-flow -->

To try the *Webhook* node, send a sample event to its *Test URL*:

```bash
curl --request POST "https://n8n.example.com/webhook/<path>" \
  --header "Content-Type: application/json" \
  --data '{
    "timestamp": "2024-09-19T04:30:26.006Z",
    "origin": "Notification",
    "entities": {
      "Event": [ { "name": "LICENSE_CREATED" } ],
      "License": [ { "number": "LN2TD47QY", "active": true, "licensee": "IKWUYQ9GR", "licenseTemplate": "E27NV3IQD" } ]
    }
  }'
```

The same license call that an *HTTP Request* node sends:

```bash
export NETLICENSING_API_KEY="YOUR_API_KEY"

curl --user "apiKey:$NETLICENSING_API_KEY" --header "Accept: application/json" \
  --data "licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_LICENSE_TEMPLATE_NUMBER" \
  https://go.netlicensing.io/core/v2/rest/license
```

## Sources

- [n8n: NetLicensing integration](https://n8n.io/integrations/netlicensing/){:target="_blank"}{:rel="noopener nofollow"}
- [n8n: Install verified community nodes](https://docs.n8n.io/integrations/community-nodes/installation/verified-install/){:target="_blank"}{:rel="noopener nofollow"}
- [n8n: Install community nodes](https://docs.n8n.io/integrations/community-nodes/installation/){:target="_blank"}{:rel="noopener nofollow"}
- [n8n: Webhook node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/){:target="_blank"}{:rel="noopener nofollow"}
- [n8n: HTTP Request node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/){:target="_blank"}{:rel="noopener nofollow"}
