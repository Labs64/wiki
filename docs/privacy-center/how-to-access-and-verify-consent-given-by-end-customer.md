---
layout: default
title: How to check the terms a customer accepted in the Shop
parent: Privacy Center
nav_order: 99
description: "See when a customer accepted your terms of service and was shown your privacy policy in NetLicensing Shop, recorded on the transaction."
permalink: how-to-access-and-verify-consent-given-by-end-customer
last_modified_at: 2026-11-27
---

How to check the terms a customer accepted in the Shop
======================================================

When a customer buys licenses in [NetLicensing Shop](netlicensing-shop), the checkout asks them to accept your terms
of service and shows them your privacy policy. NetLicensing records this on the purchase *Transaction*, so you can show
later what the customer accepted and when.

Keep in mind that this record is evidence of accepted terms. It is not GDPR consent. Licensing a product a customer
bought usually relies on the contract (Article 6(1)(b) GDPR), and you only need proof of consent (Article 7(1)) where
you actually rely on consent, for example for marketing emails.

Where to find the record
------------------------

Open the transaction in the *NetLicensing Management Console*, or read it with the
[Transaction Services](transaction-services) of the API.

<img src="assets/images/gdpr-verify-consent.png" title="Transaction: accepted terms" alt="Transaction details in the Management Console showing the consent timestamp and the privacy policy and terms of service links" />

The transaction holds these properties:

-   *Consent Timestamp*: when the customer accepted. It uses the NetLicensing server time zone, so convert it to yours
    or your customer's if you need the exact local time.
-   *Consent Privacy Policy*: the link to the privacy policy [set in your vendor profile](how-to-maintain-vendor-account-data).
-   *Consent Terms Of Service*: the link to the terms of service set in your vendor profile.

The links point to your documents as they are online. Keep earlier versions of your terms and privacy policy, so you
can show which text a customer accepted at the time.

If you sell through another shop
--------------------------------

If customers buy in an external shop or billing platform and NetLicensing only fulfils the order, that shop collects
acceptance of your terms and any consent. Ask its provider how it records them.
