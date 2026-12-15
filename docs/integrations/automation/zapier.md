---
layout: default
title: "Zapier Integration"
nav_title: Zapier
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 10
description: "Connect NetLicensing to other apps with Zapier: the NetLicensing app has triggers, actions and searches for customers, licenses and products; Webhooks by Zapier covers every other event and API call."
permalink: zapier
last_modified_at: 2026-12-15
---

{{ page.title }}
================

[Zapier](https://zapier.com/apps/netlicensing/integrations){:target="_blank"}{:rel="noopener"} connects NetLicensing to other apps. There are two parts: the **NetLicensing app** in Zapier, which Labs64 publishes and maintains, and the generic **Webhooks by Zapier** app for everything the NetLicensing app does not cover.

## The NetLicensing app

The app on Zapier's [NetLicensing page](https://zapier.com/apps/netlicensing/integrations){:target="_blank"}{:rel="noopener"} offers:

| Type | Name | What it does |
|------|------|--------------|
| Trigger | **New Licensee** | Starts a Zap when a licensee (customer) is created. NetLicensing calls Zapier; no polling |
| Trigger | **New Licensee (Polling)** | The same, but Zapier checks on a schedule. Use it for licensees created through the API, including by **Create Licensee** |
| Trigger | **New License** | Starts a Zap when a license is created. NetLicensing calls Zapier |
| Trigger | **New Product** | Starts a Zap when a product is created. Zapier checks on a schedule |
| Action | **Create Licensee** | Creates a licensee. Required: `Product Number` |
| Action | **Create License** | Creates a license. Required: `Licensee Number`, `License Template Number`, `Active`. Optional: `Number`, `Name`, `Start Date`, `Time Volume`, `Quantity` and more |
| Action | **Create Product** | Creates a product. Required: `Name` |
| Action | **Validate Licensee** | Checks what a licensee may use and returns each product module with its result |
| Action | **Activate or Deactivate Licensee** | Blocks or unblocks a customer |
| Action | **Activate or Deactivate License** | Revokes or restores one license |
| Search | **Find Licensee**, **Find Product** | Finds one by its number; **Find Licensee** also by email. Can create it if it is missing |

The triggers **New Licensee** and **New License** register a [notification](notifications) in your NetLicensing account when you turn the Zap on and remove it when you turn the Zap off. A notification uses one slot of your plan. For a license whose template has no price, NetLicensing's message does not name the license, and **New License** reports an error.

**Which fields exist.** The README of the app lists every field of every step. Which license fields NetLicensing requires depends on the [license template](licensing-models). A license gets its price and currency from the template.

### Connect the app

1. In the Management Console, open *Settings / API Access* and create an [API key](security#api-key-identification). Give it the lowest role that covers your Zap:

   | Role | Enough for |
   |------|------------|
   | `ROLE_APIKEY_ANALYTICS` | the searches and the **New Product** trigger |
   | `ROLE_APIKEY_OPERATION` | also creating licensees and licenses |
   | `ROLE_APIKEY_MAINTENANCE` | also creating products |
   | `ROLE_APIKEY_ADMIN` | also the **New Licensee** and **New License** triggers, which register a notification |

2. In Zapier, add NetLicensing to a Zap and connect the account with the API key.

The app's source code and its README are on [GitHub](https://github.com/Labs64/NetLicensing-Zapier){:target="_blank"}{:rel="noopener"}, under the Apache 2.0 license.

### Things to know

- **Make Create License safe to repeat.** Set **Number** to an ID from your source, such as a payment ID. A second run fails instead of creating another license.
- **Validation can change data.** Depending on the licensing model, a validation starts a trial, takes a floating session or uses up quota. Turn on **Dry Run** in **Validate Licensee** to check without saving anything.
- **Searches by email read the whole list.** A search by email reads your licensee list, 100 entries per API call, and every call counts towards your plan's [monthly API calls](faq-api-rate-limit). If you know the number, use it. Set **Product Number** if you sell several products. The search stops with an error above 10,000 licensees.
- **Newer fields.** **Dry Run** and the **Product Number** of **Find Licensee** need a newer version of the app than 0.10.0. If you do not see them in the Zap editor, Zapier has not released that version yet.
- **Yes or No fields** also accept `true`, `false`, `yes`, `no`, `1` or `0` from a previous step. Any other value stops the action.

## React to other NetLicensing events: Catch Hook

The app starts a Zap on a new customer, license or product. For the other events, `PAYMENT_TRANSACTION_PROCESSED` and `WARNING_LEVEL_CHANGED`, use Zapier's *Webhooks by Zapier* app. Its trigger **Catch Hook** gives the Zap a unique URL (of the form `https://hooks.zapier.com/hooks/catch/...`) that accepts `GET`, `PUT` or `POST` requests and parses the request body.

1. In a new Zap, choose *Webhooks by Zapier* and the event *Catch Hook*. Copy the URL.
2. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification) of type `WEBHOOK` with that URL as the endpoint, and select the events you need.
3. Add the steps you want after the trigger. The event name is in the payload at `entities.Event[0].name`: `LICENSEE_CREATED`, `LICENSE_CREATED`, `PAYMENT_TRANSACTION_PROCESSED` or `WARNING_LEVEL_CHANGED`. See [Notifications](notifications#payload-structure) for the payload of each event.

## Act in NetLicensing beyond the app: Custom Request

For an operation that the NetLicensing app does not offer, for example extending a license, use *Webhooks by Zapier* with the action **Custom Request**. It has the fields *Method*, *URL*, *Data*, *Basic Auth* and *Headers* and calls any [REST API](restful-api) endpoint. Creating a license, for comparison:

| Setting | Value |
|---------|-------|
| Method | `POST` |
| URL | `https://go.netlicensing.io/core/v2/rest/license` |
| Data | `licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_TEMPLATE_NUMBER` |
| Headers | `Content-Type: application/x-www-form-urlencoded`, `Accept: application/json`, and `Authorization: Basic <base64 of apiKey:YOUR_API_KEY>` |

The [License Services](license-services#create-license) page lists all parameters. Test every step with Zapier's step tester before you turn the Zap on.

## Example: tell your team about a new customer

1. Trigger: *NetLicensing*, **New Licensee**.
2. Action: any Zapier app, such as email or chat, using the customer `name` and `number`.

## Example: create a license when a payment succeeds elsewhere

1. Trigger: the payment app of your choice.
2. Action: *NetLicensing*, **Find or Create Licensee**.
3. Action: *NetLicensing*, **Create License**, with the licensee number from step 2 and your payment ID as **Number**.

For platforms with their own webhooks and signature checks, see the [billing platform guides](billing-platforms).

## Example: the calls

<a href="assets/images/integrations/zapier-flow.svg" class="imagelink" data-lightbox="zapier-flow" data-title="NetLicensing notification to an automation tool" data-alt="NetLicensing posts a notification to a webhook trigger; the automation tool filters and maps it, then calls another app or the NetLicensing API.">
  <img alt="NetLicensing posts a notification to a webhook trigger; the automation tool filters and maps it, then calls another app or the NetLicensing API." src="assets/images/integrations/zapier-flow.svg" width="100%" />
</a>

<!-- diagram-text:zapier-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>NetLicensing → Automation tool: notification (POST) (trigger: webhook)</li>
<li>Automation tool: steps: filter, map</li>
<li>Automation tool → Other apps / NetLicensing: action: HTTP request (e.g. POST /license)</li>
</ol>
</details>
<!-- /diagram-text:zapier-flow -->

### 1. Test your Catch Hook URL

Replace the placeholders with the numbers of your Catch Hook URL. Send a NetLicensing-shaped event to the hook before you create the notification, so the Zap editor can show you the fields:

```bash
curl --request POST "https://hooks.zapier.com/hooks/catch/YOUR_ACCOUNT_ID/YOUR_HOOK_ID/" \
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

The body is the `LICENSE_CREATED` notification from the [Notifications](notifications#payload-structure) page.

### 2. The call behind *Create License* and *Custom Request*

**Create License** and the Custom Request settings above send this request. Run it with curl first to check the API key and the numbers; replace the `YOUR_...` values:

```bash
curl --user "apiKey:YOUR_API_KEY" --header "Accept: application/json" \
  --data "licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_TEMPLATE_NUMBER" \
  https://go.netlicensing.io/core/v2/rest/license
```

`--user` sends the same `Authorization: Basic <base64 of apiKey:YOUR_API_KEY>` header that you enter in Zapier. No account yet? The public demo account (user `demo`, password `demo`) works with every endpoint; see [Try the API without an account](faq-try-api-without-account).

## Sources

- [Zapier: NetLicensing integrations](https://zapier.com/apps/netlicensing/integrations){:target="_blank"}{:rel="noopener"}
- [Zapier: Webhooks by Zapier](https://zapier.com/apps/webhook/integrations){:target="_blank"}{:rel="noopener nofollow"}
- [Zapier: Trigger Zap workflows from webhooks](https://help.zapier.com/hc/en-us/articles/8496288690317-Trigger-Zaps-from-webhooks){:target="_blank"}{:rel="noopener nofollow"}
- [NetLicensing-Zapier on GitHub: README and releases](https://github.com/Labs64/NetLicensing-Zapier){:target="_blank"}{:rel="noopener"}
