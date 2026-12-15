---
layout: default
title: "Microsoft Power Automate Integration"
nav_title: Power Automate
parent: Automation and Alerts
grand_parent: Integrations
nav_order: 36
description: "Use Microsoft Power Automate with NetLicensing: an HTTP request trigger receives NetLicensing notifications, the HTTP action creates customers and licenses through the REST API."
permalink: power-automate
last_modified_at: 2026-12-15
---

{{ page.title }}
================

In short: a Power Automate flow can start from a NetLicensing notification (the *When an HTTP request is received*
trigger) and can call the NetLicensing REST API (the *HTTP* action). This is the Microsoft 365 counterpart of the
[Azure Logic Apps](azure-logic-apps) guide; the pattern is the same.

[Microsoft Power Automate](https://www.microsoft.com/en-us/power-platform/products/power-automate){:target="_blank"}{:rel="noopener nofollow"}
is Microsoft's workflow automation service for Microsoft 365 organizations. NetLicensing does not provide a Power
Automate connector, so the generic HTTP trigger and action do the work. The HTTP action is a premium connector and
needs a Power Automate licence that includes it.

## React to NetLicensing events: HTTP request trigger

1. Create an instant cloud flow with the **When an HTTP request is received** trigger and copy the generated URL.
2. In the Management Console, open *Settings / Notifications* and [create a notification](notifications#creating-a-new-notification)
   of type `WEBHOOK`. Paste the Power Automate URL as the endpoint and select the events you need.
3. Run the flow once and let NetLicensing send one notification, then generate the trigger schema from the payload. The
   event name is at `entities.Event[0].name`: `LICENSEE_CREATED`, `LICENSE_CREATED`,
   `PAYMENT_TRANSACTION_PROCESSED` or `WARNING_LEVEL_CHANGED`. See [Notifications](notifications#payload-structure)
   for each payload.

Keep the generated URL secret: it carries a signature in the query string, and NetLicensing notifications cannot send
custom headers. NetLicensing does not guarantee delivery of a notification, so build the flow to handle a missed or
repeated event.

## Act in NetLicensing: HTTP action

The **HTTP** action calls any endpoint of the [REST API](restful-api). Create a license:

| Setting | Value |
|---------|-------|
| Method | `POST` |
| URI | `https://go.netlicensing.io/core/v2/rest/license` |
| Headers | `Accept: application/json`, `Content-Type: application/x-www-form-urlencoded` |
| Authentication | Basic, user name `apiKey`, password your [API key](security#api-key-identification) |
| Body | `licenseeNumber=IKWUYQ9GR&licenseTemplateNumber=EUJK1BXQ52&number=pay-98765` |

The same action creates a customer ([`POST /licensee`](licensee-services#create-licensee) with `productNumber`) and
deactivates a license (`POST /license/{licenseNumber}` with `active=false`, see
[License Services](license-services#update-license)).

Creating a license or customer with a `number` that already exists returns HTTP `400` with
`DuplicateEntityException`. Configure the action's run-after settings so a duplicate counts as "already done"; see
[IDs as numbers](billing-platforms#platform-ids).

## Example: create a license when a payment succeeds elsewhere

1. A trigger of the payment platform, or the HTTP request trigger receiving its webhook.
2. *HTTP* action: create the licensee.
3. *HTTP* action: create the license for that licensee.

Platforms differ in how they sign their webhooks. Check the platform's method in the
[billing platform guides](billing-platforms) before you rely on an unsigned receiver.

---

You run this integration yourself; NetLicensing does not host a Power Automate connector. Verify the Power Automate
details and licensing against Microsoft's documentation before you go live. Back to
[Automation and Alerts](automation-platforms).
