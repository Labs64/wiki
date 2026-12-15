---
layout: default
title: "Pipedream Integration"
nav_title: Pipedream
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 34
description: "Use Pipedream with NetLicensing: an HTTP endpoint receives NetLicensing notifications, code steps create customers and licenses through the REST API."
permalink: pipedream
last_modified_at: 2026-12-15
---

{{ page.title }}
================

In short: a Pipedream workflow can start from a NetLicensing notification (an *HTTP endpoint* source) and can call the
NetLicensing REST API from a code step. Pipedream is developer-first, so the REST calls are plain code rather than
form fields.

[Pipedream](https://pipedream.com){:target="_blank"}{:rel="noopener nofollow"} runs workflows built from triggers and
code steps in Node.js or Python. NetLicensing does not provide a Pipedream app, so the generic HTTP endpoint and your
own code do the work.

## React to NetLicensing events: HTTP endpoint

1. Create a workflow with an **HTTP endpoint** trigger and copy the generated URL.
2. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification)
   of type `WEBHOOK`. Paste the Pipedream URL as the endpoint and select the events you need.
3. Send one notification and inspect the event. The event name is in the payload at `entities.Event[0].name`:
   `LICENSEE_CREATED`, `LICENSE_CREATED`, `PAYMENT_TRANSACTION_PROCESSED` or `WARNING_LEVEL_CHANGED`. See
   [Notifications](notifications#payload-structure) for each payload.

Keep the endpoint URL secret: NetLicensing notifications cannot send custom headers, so the URL itself is the
credential. NetLicensing does not guarantee delivery of a notification, so build the workflow to handle a missed or
repeated event.

## Act in NetLicensing: code step

Store the [API key](security#api-key-identification) as a Pipedream environment variable or connected account, never in
the code. Create a license:

```js
const body = new URLSearchParams({
  number: "pay-98765",
  licenseeNumber: "IKWUYQ9GR",
  licenseTemplateNumber: "EUJK1BXQ52",
});
const response = await fetch("https://go.netlicensing.io/core/v2/rest/license", {
  method: "POST",
  headers: {
    Accept: "application/json",
    "Content-Type": "application/x-www-form-urlencoded",
    Authorization: "Basic " + Buffer.from(`apiKey:${process.env.NETLICENSING_API_KEY}`).toString("base64"),
  },
  body,
});
```

The same pattern creates a customer ([`POST /licensee`](licensee-services#create-licensee) with `productNumber`) and
deactivates a license (`POST /license/{licenseNumber}` with `active=false`, see
[License Services](license-services#update-license)).

Creating a license or customer with a `number` that already exists returns HTTP `400` with
`DuplicateEntityException`. Treat the duplicate as "already done" so a repeated run is safe; see
[IDs as numbers](billing-platforms#platform-ids).

## Example: create a license when a payment succeeds elsewhere

1. A trigger of the payment platform, or an HTTP endpoint receiving its webhook. Verify the platform's webhook
   signature in code before you act; see the [billing platform guides](billing-platforms).
2. Code step: create the licensee.
3. Code step: create the license for that licensee.

---

You run this integration yourself; NetLicensing does not host a Pipedream app. Verify the Pipedream details against
its documentation before you go live. Back to [Automation and Alerts](automation-platforms).
