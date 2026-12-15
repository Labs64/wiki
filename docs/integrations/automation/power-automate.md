---
layout: default
title: "Microsoft Power Automate Integration"
nav_title: Power Automate
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 36
description: "Use Microsoft Power Automate with NetLicensing: the HTTP request trigger (set to Anyone) receives NetLicensing notifications, the HTTP action creates customers and licenses through the REST API."
permalink: power-automate
last_modified_at: 2026-12-15
---

{{ page.title }}
================

In short: a Power Automate cloud flow can start from a NetLicensing notification (the *When an HTTP request is received* trigger) and can call the NetLicensing REST API (the *HTTP* action). This is the Microsoft 365 counterpart of the [Azure Logic Apps](azure-logic-apps) guide; the pattern is the same. One setting differs and is easy to miss: the trigger must be set to **Anyone**.

[Microsoft Power Automate](https://learn.microsoft.com/en-us/power-automate/){:target="_blank"}{:rel="noopener nofollow"} is Microsoft's workflow automation service. NetLicensing does not provide a Power Automate connector, so the generic HTTP trigger and action do the work.

**Check your licence first.** Microsoft's licence overview says the *Free* Power Automate licence covers cloud flows with standard connectors only, and that premium connectors need a Premium, Trial or Process licence. Confirm in the [licence types](https://learn.microsoft.com/en-us/power-platform/admin/power-automate-licensing/types){:target="_blank"}{:rel="noopener nofollow"} and in your own designer that your plan includes the HTTP trigger and the HTTP action before you build.

## React to NetLicensing events: HTTP request trigger

1. Create an *instant cloud flow* with the trigger **When an HTTP request is received**.
2. Set the trigger's **authentication parameter** to **Anyone**. Microsoft describes three modes: *Any user in my tenant*, *Specific users in my tenant* and *Anyone*. The first two require the caller to send a Microsoft Entra bearer token. NetLicensing notifications cannot send headers, so they are refused unless the trigger is set to *Anyone*. In the new designer the parameter is on the configuration panel on the left; in the classic designer it is on the trigger card.
3. Save the flow. Power Automate then shows the **HTTP POST URL**; copy it.
4. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification) of type `WEBHOOK`. Paste the URL as the endpoint and select the events you need.
5. Let NetLicensing send one notification, or send the test request below, then look at the flow run to see the payload.

The event name is at `entities.Event[0].name`: `LICENSEE_CREATED`, `LICENSE_CREATED`, `PAYMENT_TRANSACTION_PROCESSED` or `WARNING_LEVEL_CHANGED`. See [Notifications](notifications#payload-structure) for each payload. In an expression, read it with:

```
triggerBody()?['entities']?['Event']?[0]?['name']
```

Add a **Condition** step that compares this value with the event you want.

**Protect the URL.** Microsoft calls *Anyone* a legacy setting with open access: anyone who has the URL (and knows the request body) can start the flow. The URL carries a signature in its `sig=` query parameter, and that signature is the only credential, so keep the URL private. If it leaks, [regenerate the SAS key](https://learn.microsoft.com/en-us/power-automate/regenerate-sas-key){:target="_blank"}{:rel="noopener nofollow"} and update the notification in NetLicensing. NetLicensing does not guarantee the delivery of a notification, so build the flow to handle a missed or repeated event; see [Notifications](notifications).

## Act in NetLicensing: HTTP action

The **HTTP** action calls any endpoint of the [REST API](restful-api). Create a license:

| Setting | Value |
|---------|-------|
| Method | `POST` |
| URI | `https://go.netlicensing.io/core/v2/rest/license` |
| Headers | `Accept` = `application/json` and `Content-Type` = `application/x-www-form-urlencoded` |
| Body | `number=YOUR_PAYMENT_ID&licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_TEMPLATE_NUMBER` |
| Authentication | *Basic*, Username `apiKey`, Password: your [API key](security#api-key-identification) |

Replace the three `YOUR_...` values with your own numbers, or insert values from earlier steps with dynamic content, for example the `licensee` of the license in the notification.

**Send a form body.** The NetLicensing API expects `application/x-www-form-urlencoded`. A JSON body gets HTTP `404`, so keep the `Content-Type` header above.

**Keep the key out of the flow.** Use a dedicated API key with the lowest [role](security#api-key-identification) that does the job, for example `ROLE_APIKEY_OPERATION` for creating customers and licenses. Avoid pasting the key into a flow that other people can edit.

The same action creates a customer ([`POST /licensee`](licensee-services#create-licensee) with `productNumber`) and deactivates a license (`POST /license/{licenseNumber}` with `active=false`, see [License Services](license-services#update-license)).

**A repeated call is an error response.** Creating a license or customer with a `number` that already exists returns HTTP `400` with `DuplicateEntityException` (see [IDs as numbers](billing-platforms#platform-ids)). An HTTP action that gets a `400` is reported as failed. To count a duplicate as "already done", configure the next step's *run after* setting to also run when the HTTP action has failed, and check the status code in an expression such as `outputs('HTTP')?['statusCode']`.

## Example: tell your team when a warning level changes

1. Trigger: *When an HTTP request is received*, with a NetLicensing notification on `WARNING_LEVEL_CHANGED`.
2. Action: any Microsoft 365 action that posts a message or sends an email, using values from the notification.

## Example: create a license when a payment succeeds elsewhere

1. A trigger of the payment platform, or the HTTP request trigger receiving its webhook.
2. *HTTP* action: create the licensee.
3. *HTTP* action: create the license for that licensee.

Platforms differ in how they sign their webhooks, and *Anyone* accepts unsigned requests. Check the platform's method in the [billing platform guides](billing-platforms) before you rely on an unsigned receiver.

## Example: the calls

<a href="assets/images/integrations/power-automate-flow.svg" class="imagelink" data-lightbox="power-automate-flow" data-title="NetLicensing notification to a Power Automate flow" data-alt="NetLicensing posts a notification to a Power Automate HTTP request trigger set to Anyone; the flow runs its steps and an HTTP action that creates a license.">
  <img alt="NetLicensing posts a notification to a Power Automate HTTP request trigger set to Anyone; the flow runs its steps and an HTTP action that creates a license." src="assets/images/integrations/power-automate-flow.svg" width="100%" />
</a>

<!-- diagram-text:power-automate-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>NetLicensing → Power Automate flow: notification (When an HTTP request is received (Anyone))</li>
<li>Power Automate flow: steps: condition, actions</li>
<li>Power Automate flow → NetLicensing / other apps: HTTP action (Basic, apiKey) (POST /license, form body)</li>
</ol>
</details>
<!-- /diagram-text:power-automate-flow -->

### 1. Test the trigger

Replace the placeholder with the HTTP POST URL of your trigger; keep the quotes, because the URL contains `&`:

```bash
curl --request POST "<HTTP POST URL of the trigger>" \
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

The body is the `LICENSE_CREATED` notification from the [Notifications](notifications#payload-structure) page. If the trigger is not set to *Anyone*, this request is refused.

### 2. The call behind the HTTP action

The action settings above send this request. Run it with curl first to check the API key and the numbers; replace the `YOUR_...` values:

```bash
curl --user "apiKey:YOUR_API_KEY" --header "Accept: application/json" \
  --data "number=YOUR_PAYMENT_ID&licenseeNumber=YOUR_LICENSEE_NUMBER&licenseTemplateNumber=YOUR_TEMPLATE_NUMBER" \
  https://go.netlicensing.io/core/v2/rest/license
```

Send the same call twice and the second answer is HTTP `400` with `DuplicateEntityException`. No account yet? The public demo account (user `demo`, password `demo`) works with every endpoint; see [Try the API without an account](faq-try-api-without-account).

## Sources

- [Microsoft: Add OAuth authentication for HTTP request triggers](https://learn.microsoft.com/en-us/power-automate/oauth-authentication){:target="_blank"}{:rel="noopener nofollow"}
- [Microsoft: Regenerate the SAS key used in HTTP trigger flows](https://learn.microsoft.com/en-us/power-automate/regenerate-sas-key){:target="_blank"}{:rel="noopener nofollow"}
- [Microsoft: Types of Power Automate licenses](https://learn.microsoft.com/en-us/power-platform/admin/power-automate-licensing/types){:target="_blank"}{:rel="noopener nofollow"}
- [Microsoft: workflow expression functions (triggerBody, outputs)](https://learn.microsoft.com/en-us/azure/logic-apps/workflow-definition-language-functions-reference){:target="_blank"}{:rel="noopener nofollow"}

---

You run this integration yourself; NetLicensing does not host a Power Automate connector. The trigger setting, the signed URL and the licence limits above come from the Microsoft pages listed. The HTTP action settings and the run-after step follow the same workflow language as the [Azure Logic Apps](azure-logic-apps) guide and were not run in a Power Automate tenant; the NetLicensing calls were tested against the live API. Verify the details in your designer before you go live. Back to [Automation and Alerts](automation-platforms).
