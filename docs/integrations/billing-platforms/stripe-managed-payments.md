---
layout: default
title: "Stripe Managed Payments Licensing Integration"
nav_title: "Stripe Managed Payments"
parent: Billing and Commerce Platforms
grand_parent: Integrations
nav_order: 271
description: "Sell through Stripe Managed Payments and license with NetLicensing: create licensees and licenses from Stripe webhooks for purchases, renewals and cancellations."
permalink: stripe-managed-payments
last_modified_at: 2026-11-27
# Not tested end to end yet. Remove after a successful sandbox run.
published: false
---

{{ page.title }}
================

In short: [Stripe Managed Payments](https://docs.stripe.com/payments/managed-payments){:target="_blank"}{:rel="noopener nofollow"}
sells your digital product with Stripe as merchant of record. It doesn't issue licenses, so your webhook receiver
creates them in NetLicensing. The NetLicensing calls are the same as in the [Stripe Billing guide](stripe-billing).

## What is different with Managed Payments

-   Turn it on in the Stripe Dashboard and give each product a tax code that Managed Payments accepts. It is available
    only to businesses in the
    [countries Stripe lists](https://docs.stripe.com/payments/managed-payments/eligibility){:target="_blank"}{:rel="noopener nofollow"}.
-   Sales go through **Checkout or Payment Links** only, with API version `2025-03-31.basil` or higher. Subscriptions
    created any other way aren't supported.
-   Stripe sends receipts and invoices, and customers manage their subscriptions at link.com.

## Create a Checkout Session

```bash
export STRIPE_SECRET_KEY="YOUR_STRIPE_SECRET_KEY"
curl https://api.stripe.com/v1/checkout/sessions -u "$STRIPE_SECRET_KEY:" \
  -H "Stripe-Version: 2025-03-31.basil" \
  -d "managed_payments[enabled]=true" \
  -d "mode=subscription" \
  -d "line_items[0][price]=PRICE_ID" \
  -d "line_items[0][quantity]=1" \
  -d "success_url=https://example.com/thanks"
```

Use `mode=payment` for a one-time purchase. A Payment Link takes the same `managed_payments[enabled]=true` parameter.

## Map the events

| Stripe event | NetLicensing |
|--------------|--------------|
| `checkout.session.completed` | Create the licensee. For a one-time payment, also create the license |
| `checkout.session.async_payment_succeeded` | For delayed payment methods: create the license now |
| `invoice.paid` | Subscriptions: create one license per paid invoice, numbered with the invoice id |
| `customer.subscription.deleted` | Deactivate the license (`active=false`) |
| Refunds and disputes | Deactivate the license of that payment |

Stripe's Managed Payments pages name the `checkout.session` events. The invoice and subscription events are those of
[Stripe Billing](stripe-billing#map-stripe-events-to-netlicensing); confirm in your sandbox that you receive them
before you go live, and which event your account sends for refunds.

## Verify and call NetLicensing

Verify each request's signature and make your calls safe to repeat, as described in the
[Stripe Billing guide](stripe-billing). Use the Stripe customer id as the licensee number and the invoice id as the
license number.

If you migrated from Lemon Squeezy and imported your license keys as licensee numbers, keep the mapping from Stripe
customer id to licensee number and use that licensee for renewals instead of creating a new one. See the
[migration guide](https://netlicensing.io/blog/2026/11/27/lemon-squeezy-license-keys-migration/).

## Test before you go live

Run in a Stripe sandbox: a one-time purchase, a subscription, a renewal, a cancellation and a refund. After each,
validate the licensee and check the result. Sandbox mode sends no automatic receipt emails.

## Sources

-   [Stripe: Managed Payments set-up](https://docs.stripe.com/payments/managed-payments/set-up){:target="_blank"}{:rel="noopener nofollow"}
-   [Stripe: how Managed Payments works](https://docs.stripe.com/payments/managed-payments/how-it-works){:target="_blank"}{:rel="noopener nofollow"}
-   [Stripe: Payment Links with Managed Payments](https://docs.stripe.com/payments/managed-payments/use-payment-links){:target="_blank"}{:rel="noopener nofollow"}
-   [Stripe: event types](https://docs.stripe.com/api/events/types){:target="_blank"}{:rel="noopener nofollow"}

---

You run this integration yourself; NetLicensing does not host a Stripe connector.
