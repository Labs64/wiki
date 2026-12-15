---
layout: default
title: "Activepieces Integration"
nav_title: Activepieces
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 32
description: "Use Activepieces with NetLicensing: a Catch Webhook trigger receives NetLicensing notifications, the Send HTTP request piece creates customers and licenses through the REST API."
permalink: activepieces
last_modified_at: 2026-12-15
---

{{ page.title }}
================

In short: an Activepieces flow can start from a NetLicensing notification (the *Catch Webhook* trigger) and can call the NetLicensing REST API (the *Send HTTP request* action of the *HTTP* piece). You get both directions without a dedicated NetLicensing piece, on Activepieces cloud or self-hosted.

[Activepieces](https://www.activepieces.com){:target="_blank"}{:rel="noopener nofollow"} is an open-source automation platform that you can use as a service or run yourself. NetLicensing does not provide an Activepieces piece, so the generic **Webhook** and **HTTP** pieces do the work.

## React to NetLicensing events: Catch Webhook

1. Create a flow and choose the **Webhook** piece with the trigger **Catch Webhook**. The step shows a *Live URL*; copy it.
2. In the step's *Security* section, set **Authentication** to `None`. NetLicensing notifications cannot send credentials or custom headers, so any other setting makes every notification fail as a rejected run.
3. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification) of type `WEBHOOK`. Paste the Live URL as the endpoint and select the events you need. NetLicensing requires an HTTPS endpoint with a public certificate, so a self-hosted Activepieces must be reachable over HTTPS.
4. To load sample data into the step before you publish the flow, send a request to the Live URL with `/test` added at the end (see the example below). Then **publish** the flow: the Live URL runs only the published flow.

The notification arrives under `body` in the trigger's output. The event name is at `body.entities.Event[0].name`: `LICENSEE_CREATED`, `LICENSE_CREATED`, `PAYMENT_TRANSACTION_PROCESSED` or `WARNING_LEVEL_CHANGED`. See [Notifications](notifications#payload-structure) for each payload. To branch on the event, add a **Router** or **Condition** step that tests this value.

Because *Authentication* is `None`, the Live URL is the only secret: keep it private and check the event data in the flow before you act on it. NetLicensing does not guarantee the delivery of a notification, so build the flow to handle a missed or repeated event; see [Notifications](notifications).

By default the trigger answers right away. To answer only after the flow has run, add `/sync` to the end of the URL and a **Return Response** step; without a reply the caller gets `408 Request Timeout`. NetLicensing needs no reply body, so the default is the better choice here.

## Act in NetLicensing: Send HTTP request

The **HTTP** piece with the action **Send HTTP request** calls any endpoint of the [REST API](restful-api). Create a license:

| Setting | Value |
|---------|-------|
| Method | `POST` |
| URL | `https://go.netlicensing.io/core/v2/rest/license` |
| Headers | `Accept` = `application/json` and `Content-Type` = `application/x-www-form-urlencoded` |
| Authentication | *Basic Auth*, Username `apiKey`, Password: your [API key](security#api-key-identification) |
| Body Type | **Raw** |
| Raw Body | `number=YOUR_PAYMENT_ID&licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_TEMPLATE_NUMBER` |

Replace the three `YOUR_...` values with your own numbers, or insert values from earlier steps with the data selector, for example the `licensee` of the license in the notification.

**Choose *Raw*, not *Form Data*.** The NetLicensing API expects an `application/x-www-form-urlencoded` body. The *Form Data* body type of the HTTP piece sends `multipart/form-data`, and the API answers it with `404`. A *JSON* body gets the same `404`.

**Keep the key out of exports.** The piece stores the Basic Auth password in the flow, and the piece itself warns that it is visible in exports. Use a dedicated API key with the lowest [role](security#api-key-identification) that does the job, for example `ROLE_APIKEY_OPERATION` for creating customers and licenses, and replace it if you share the flow.

The same piece creates a customer ([`POST /licensee`](licensee-services#create-licensee) with `productNumber`) and deactivates a license (`POST /license/{licenseNumber}` with `active=false`, see [License Services](license-services#update-license)).

**A repeated call is an error response.** Creating a license or customer with a `number` that already exists returns HTTP `400` with `DuplicateEntityException` (see [IDs as numbers](billing-platforms#platform-ids)). By default the step then fails the run. Under *On Failure* (an advanced setting of the step) choose **Continue flow on 4xx errors** if a duplicate should count as "already done", and let the next step decide what to do.

## Example: tell your team when a warning level changes

1. Trigger: *Webhook*, *Catch Webhook*, with a NetLicensing notification on `WARNING_LEVEL_CHANGED`.
2. Action: any Activepieces piece that sends a message or an email, using the values from `body.entities` in the notification.

## Example: create a license when a payment succeeds elsewhere

1. Trigger: a piece of the payment platform, or *Catch Webhook* receiving its webhook.
2. *Send HTTP request*: create the licensee.
3. *Send HTTP request*: create the license for that licensee.

Platforms differ in how they sign their webhooks. *Catch Webhook* can check Basic credentials, a shared header value or an HMAC signature over the raw body; use the method that your platform supports. Check the platform's method in the [billing platform guides](billing-platforms) before you rely on an unsigned receiver.

## Example: the calls

<a href="assets/images/integrations/activepieces-flow.svg" class="imagelink" data-lightbox="activepieces-flow" data-title="NetLicensing notification to an Activepieces flow" data-alt="NetLicensing posts a notification to an Activepieces Catch Webhook trigger; the flow runs its steps and a Send HTTP request step that creates a license.">
  <img alt="NetLicensing posts a notification to an Activepieces Catch Webhook trigger; the flow runs its steps and a Send HTTP request step that creates a license." src="assets/images/integrations/activepieces-flow.svg" width="100%" />
</a>

<!-- diagram-text:activepieces-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>NetLicensing → Activepieces flow: notification (Catch Webhook (Authentication: None))</li>
<li>Activepieces flow: steps: filter, map</li>
<li>Activepieces flow → NetLicensing / other apps: Send HTTP request (Basic, apiKey) (POST /license, Raw form body)</li>
</ol>
</details>
<!-- /diagram-text:activepieces-flow -->

### 1. Test the Catch Webhook

Replace the placeholder with the *Live URL* of your step and keep `/test` at the end. The request fills the step with sample data without running the published flow:

```bash
curl --request POST "<Live URL of the Catch Webhook step>/test" \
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

### 2. The call behind the HTTP step

The step settings above send this request. Run it with curl first to check the API key and the numbers; replace the `YOUR_...` values:

```bash
curl --user "apiKey:YOUR_API_KEY" --header "Accept: application/json" \
  --data "number=YOUR_PAYMENT_ID&licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_TEMPLATE_NUMBER" \
  https://go.netlicensing.io/core/v2/rest/license
```

`--data` sends the body as `application/x-www-form-urlencoded`, like the *Raw* body with the header above. Send the same call twice and the second answer is HTTP `400` with `DuplicateEntityException`.

No account yet? The public demo account (user `demo`, password `demo`) works with every endpoint; see [Try the API without an account](faq-try-api-without-account).

## Sources

- [Activepieces: Webhook piece](https://www.activepieces.com/pieces/webhook){:target="_blank"}{:rel="noopener nofollow"}
- [Activepieces: HTTP piece](https://www.activepieces.com/pieces/http){:target="_blank"}{:rel="noopener nofollow"}
- [Activepieces on GitHub: the Webhook and HTTP pieces](https://github.com/activepieces/activepieces/tree/main/packages/pieces/core){:target="_blank"}{:rel="noopener nofollow"}

---

You run this integration yourself; NetLicensing does not host an Activepieces piece. The Activepieces details on this page are based on the sources above, and the NetLicensing calls it relies on were tested against the live API. Activepieces changes its product, so verify the details against the linked pages before you go live. Back to [Automation and Alerts](automation-platforms).
