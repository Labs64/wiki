---
layout: default
title: Privacy Center
nav_order: 130
has_children: true
has_toc: false
description: "GDPR and NetLicensing: who is controller and processor, the Data Processing Agreement, and how to answer your customers' access, correction, export and erasure requests."
permalink: privacy-center
last_modified_at: 2026-11-27
---

Privacy Center
==============

-   [NetLicensing and the GDPR at a glance](#netlicensing-and-the-gdpr-at-a-glance)
-   [Who is controller and who is processor?](#who-is-controller-and-who-is-processor)
-   [What Labs64 commits to as your processor](#what-labs64-commits-to-as-your-processor)
-   [Your tasks as controller](#your-tasks-as-controller)
-   [Answering your customers' requests](#answering-your-customers-requests)
-   [Your own vendor account](#your-own-vendor-account)
-   [GDPR basics](#gdpr-basics)
-   [Guides](#guides)

This page explains how the EU General Data Protection Regulation (GDPR) applies when you use NetLicensing, and which
tools help you meet your obligations. It is general information, not legal advice. Please ask your own legal counsel
how the GDPR applies to your organization.

For hosting, security measures, subprocessors and legal documents, see the [Trust page](https://netlicensing.io/trust/).

NetLicensing and the GDPR at a glance
=====================================

| Question | Answer |
|----------|--------|
| Who operates NetLicensing? | Labs64 GmbH, Munich, Germany |
| Who is responsible for your customers' data? | You, as **controller**. Labs64 processes it on your behalf as **processor** |
| Is there a Data Processing Agreement? | Yes. We conclude a [DPA](data-processing-agreement-dpa) under Article 28 GDPR with every vendor who asks, free of charge |
| Where is the data hosted? | The shared cloud runs on AWS in Ireland (EU). With Select and Enterprise, you can choose the AWS location of a managed dedicated environment. See [processing locations](#what-labs64-commits-to-as-your-processor) |
| Can we answer access, correction, export and erasure requests? | Yes, in the Management Console or through the API. See the [guides](#guides) |
| Which authority supervises Labs64? | The Bavarian State Office for Data Protection Supervision ([BayLDA](https://www.lda.bayern.de/){:target="_blank"}{:rel="noopener nofollow"}) |

Who is controller and who is processor?
=======================================

A **controller** decides why and how personal data is processed. A **processor** processes personal data on behalf of
a controller and only on its instructions (Article 4(7) and (8) GDPR).

| Data | Controller | Processor |
|------|------------|-----------|
| Your customers' data in NetLicensing: licensees, licenses, transactions, custom properties, validation requests | **You**, the vendor | Labs64 |
| Your own vendor account: sign-in, profile, billing, support | Labs64 | – |
| Payments in NetLicensing Shop | Governed by your agreement with the payment provider you connect (PayPal or Stripe) | – |

You decide which personal data your products and back end send to NetLicensing. Labs64 processes that data only to
provide the service.

What Labs64 commits to as your processor
========================================

The [Data Processing Agreement](data-processing-agreement-dpa) sets out our obligations. Among other things, Labs64:

-   processes your customers' data only on your instructions and for no other purpose (DPA article 1);
-   keeps it confidential and requires the same duties from any third party it engages (articles 5 and 9);
-   notifies you without undue delay of a personal data breach, with its cause, consequences and the measures taken
    (article 6);
-   passes on to you any request a data subject sends to Labs64 directly (article 8);
-   tells you on request which third parties it engages and in which countries data is processed (articles 3 and 5);
-   allows audits by an independent third party under the conditions in article 10.

The shared cloud runs on AWS in Ireland (EU). With Select and Enterprise, you can choose the AWS location of a managed
dedicated environment. The DPA also permits processing outside the EU where the country ensures an adequate level of
protection (article 3).

Your tasks as controller
========================

-   **Lawful basis.** Make sure you may process each piece of customer data you send to NetLicensing (Article 6 GDPR).
    Licensing a product a customer bought is usually necessary for the contract. Consent is only one of several lawful
    bases, so you rarely need it for licensing.
-   **Information.** Tell your customers that NetLicensing processes their data for you (Articles 13 and 14 GDPR). Our
    [privacy statement template](privacy-statement-data-processing-by-netlicensing) gives you text to adapt.
-   **Data minimisation.** Send only what licensing needs. A pseudonymous licensee number, such as an installation or
    account ID, is often enough. Keep names and addresses in your CRM and refer to them by ID. Don't store special
    categories of personal data, such as health data, in NetLicensing.
-   **Storage limitation.** Delete customer data you no longer need. See
    [how to delete licensee data](how-to-delete-licensee-data).
-   **Security.** Keep admin credentials on your servers, ship only licensee-role
    [API keys](faq-api-key-in-client-application) in your products, and turn on two-factor authentication for your
    vendor account.
-   **Breaches.** If we notify you of a personal data breach, you decide whether to report it to your supervisory
    authority (within 72 hours where required, Article 33 GDPR) and whether to inform the people affected (Article 34).
-   **Records.** List NetLicensing as a processor in your records of processing activities (Article 30 GDPR).

Answering your customers' requests
==================================

Your customers can exercise their rights against you as controller. NetLicensing gives you the tools to respond. If a
customer contacts Labs64 directly, we pass the request on to you.

| Right | GDPR | How to respond with NetLicensing |
|-------|------|----------------------------------|
| Access | Art. 15 | [Look up the licensee's data](how-to-access-and-update-licensee-data) and [export it](how-to-export-licensee-data) |
| Rectification | Art. 16 | [Update the licensee's data](how-to-access-and-update-licensee-data) |
| Erasure | Art. 17 | [Delete the licensee](how-to-delete-licensee-data); check first whether you must keep data, for example invoices |
| Restriction | Art. 18 | Deactivate the licensee (`active=false`) so it can't obtain new licenses and validation is disabled, while the data is kept |
| Portability | Art. 20 | [Export the data](how-to-export-licensee-data) as JSON or XML |

You must answer without undue delay and in any event within one month (Article 12(3) GDPR).

Your own vendor account
=======================

For your vendor account, Labs64 is the controller. The [Labs64 privacy policy](https://www.labs64.com/legal/privacy-policy/){:target="_blank"}{:rel="noopener"}
describes this processing and your rights. You can [update your account data](how-to-maintain-vendor-account-data) at
any time. When you close your account, we delete your data, except records we must keep by law, such as invoices and
accounting records.

GDPR basics
===========

The GDPR is Regulation (EU) 2016/679 of the European Parliament and of the Council. It was adopted on 27 April 2016,
replaced Directive 95/46/EC, and has applied since 25 May 2018 in all EU member states. It also applies in the European
Economic Area.

-   **Who it applies to:** organizations established in the EU, and organizations outside the EU that offer goods or
    services to people in the EU or monitor their behaviour there (Article 3). What counts is where people are, not
    their citizenship.
-   **Personal data:** any information relating to an identified or identifiable person (Article 4(1)), for example a
    name, an email address, an IP address or an online identifier. Pseudonymised data, such as a customer number you
    can link to a person, is still personal data.
-   **Processing:** any operation on personal data, such as collecting, storing, using, transmitting or deleting it
    (Article 4(2)). If a licensee, license or transaction in your account contains a customer's name or email address,
    you process personal data.

Guides
======

-   [Data Processing Agreement (DPA)](data-processing-agreement-dpa)
-   [Privacy statement template: data processing by NetLicensing](privacy-statement-data-processing-by-netlicensing)
-   [How to access and update licensee data](how-to-access-and-update-licensee-data)
-   [How to export licensee data](how-to-export-licensee-data)
-   [How to delete licensee data](how-to-delete-licensee-data)
-   [How to check the terms a customer accepted in the Shop](how-to-access-and-verify-consent-given-by-end-customer)
-   [How to maintain vendor account data](how-to-maintain-vendor-account-data)

------------------------------------------------------------------------

Questions about the GDPR and NetLicensing? Email
<a href="mailto:info@netlicensing.io" class="external-link">info@netlicensing.io</a>.
