---
layout: default
title: "PayPal Transaction Limits for Software Sellers"
parent: FAQ & Troubleshooting
nav_order: 100
description: "PayPal transaction limits, the 200 euro question, the currency conversion error and how a PayPal payment becomes a software license."
last_modified_at: 2026-11-26
alternates:
  - lang: en
    url: /faq-paypal-transaction-limit
  - lang: de
    url: /faq-paypal-transaction-limit-de
  - lang: x-default
    url: /faq-paypal-transaction-limit
permalink: faq-paypal-transaction-limit
faq_category: Troubleshooting
---

{{ page.title }}
=============

[Diese Seite auf Deutsch](faq-paypal-transaction-limit-de)

## Question

* What is the maximum amount allowed for a single PayPal transaction?

## Answer

PayPal sets limits by country and account status, and changes them from time to time. The table shows only what PayPal states on its own pages, as checked on 26 November 2026.

| Country | Unverified account | Verified account | PayPal source |
| --- | --- | --- | --- |
| United States | One-time payment of up to USD 4,000; a limit also applies to the total amount | No limit on the total amount sent; up to USD 60,000 in a single transaction, which PayPal may limit to USD 10,000 | <a href="https://www.paypal.com/us/cshelp/article/what%E2%80%98s-the-maximum-amount-i-can-send-with-my-paypal-account-help286" target="_blank" rel="noopener nofollow" class="external-link">Help Center</a> |
| Canada | A limit applies to the total amount; you see it when you send money | No limit on the total amount sent; up to USD 60,000 in a single transaction, which PayPal may limit to USD 10,000 | <a href="https://www.paypal.com/ca/cshelp/article/what%E2%80%98s-the-maximum-amount-i-can-send-with-my-paypal-account-help286" target="_blank" rel="noopener nofollow" class="external-link">Help Centre</a> |
| India, export payments | Not stated by account status | Exports of more than USD 10,000 per transaction are not allowed through PayPal's export payment services (all accounts) | <a href="https://www.paypal.com/in/legalhub/paypal/useragreement-full" target="_blank" rel="noopener nofollow" class="external-link">User Agreement</a>, updated 13 January 2025 |

Amounts can vary with your currency.

**Germany, the United Kingdom, France, Australia and other countries:** we found no published figure to quote here. Check the limit shown in your PayPal account or contact PayPal.

The buyer's side can add further limits, for example from the credit card or bank account used to pay.

## Is there a 200 euro limit?

We could not find a PayPal help page or user agreement that sets a general 200 euro limit for accounts or payments (checked 26 November 2026). If PayPal shows you such a limit, it applies to your account or situation: check the message and your account overview, and ask PayPal.

## "We aren't able to process your payment using your PayPal account"

One cause we know from NetLicensing Shop: buyer and merchant use different main currencies and the merchant account blocks currency conversion. PayPal then shows:

> We aren't able to process your payment using your PayPal account at this time. Please go back to the merchant and try using a different payment method.

The merchant fixes it in the PayPal Business account under the payment receiving preferences, by accepting and converting such payments. The [currency conversion FAQ](faq-paypal-currency-conversion-error) shows the screens. PayPal can show the same message for other reasons, so if the setting is already correct, contact PayPal.

## Selling licenses with PayPal

<img src="assets/images/netlicensing-paypal-checkout-to-license.png" alt="The customer buys in NetLicensing Shop, pays with PayPal into the vendor account, a license is created and the next validation reports it" width="100%">

1. Use a PayPal Business account and grant NetLicensing the API permissions.
2. For recurring payments, set up Instant Payment Notification.
3. Enable PayPal under *Settings / Payment Methods* in the Management Console.

The [PayPal integration guide](paypal) has each step. It also notes that PayPal does not allow recurring payments for buyers from Germany and China. Payments go directly to your PayPal account. PayPal payments are available on every [NetLicensing plan](https://netlicensing.io/pricing/).

## References

- NetLicensing [PayPal](paypal) integration
- [Currency conversion error](faq-paypal-currency-conversion-error)
