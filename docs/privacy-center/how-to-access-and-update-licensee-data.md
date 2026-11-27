---
layout: default
title: How to access and update licensee data
parent: Privacy Center
nav_order: 99
description: "Find and update the personal data stored for a licensee (customer) in NetLicensing, to answer GDPR access and rectification requests."
permalink: how-to-access-and-update-licensee-data
last_modified_at: 2026-11-27
---

How to access and update licensee data
======================================


<span class="veryhardreadability">In NetLicensing the personal data of
the data subjects is usually </span><span class="passivevoice">being
stored</span><span class="veryhardreadability"> in the *Licensee*,
*License* and *Transaction* entities (please refer to the [NetLicensing
Object Model](object-model) for more info on
the entities relationship)</span>.

You can always access the data stored in those entities using following
options:



NetLicensing Management Console
-------------------------------

1.  Log in to the Management Console with your vendor account.
2.  Open <a href="https://ui.netlicensing.io/#/customers" class="external-link">Customers</a> and select the customer.
3.  View the stored data on the customer's tabs, change it where needed and click **Update**.

The customer's licenses and transactions can hold personal data too, so check them as well.

<a href="assets/images/customer-aliases.png" class="imagelink" data-lightbox="gdpr-customer" data-title="Management Console: customer details">
  <img alt="Customer details in the Management Console, with tabs for the customer's data and the Update button" src="assets/images/customer-aliases.png" width="100%" />
</a>

NetLicensing RESTful API
------------------------

[NetLicensing RESTful API](restful-api) offers you an automated way to
access subject's data from your products, services and/or internal
systems, such as CRM, ERP.

Please refer to the documentation for the LIST, GET and UPDATE
operations of the corresponding service:

-   [Licensee Services](licensee-services) - to access and
    modify the *Licensee* entities
-   [License Services](license-services) - to access and
    modify the *License* entities
-   [Transaction Services](transaction-services) - to
    access and modify the *Transaction* entities

Tips
----

-   NetLicensing entities model support [Custom
    Properties](custom-properties), which can be used to
    store any licensing relevant information. We encourage you to design
    the data model with the data privacy in mind and also following
    separation of concern principles. So, for instance, you might store
    the personal data (name, address, etc.) of your customers (Licensee)
    in your CRM system and use customer id as a reference to the
    NetLicensing entities.
-   Follow the *data minimisation* principle (Article 5(1)(c) GDPR) while
    designing the data model. So, for instance, storing of the
    customer's age is definitely possible, but might be not really
    needed in the context of NetLicensing license management.
-   Assess the customers' data stored in your NetLicensing vendor
    account regularly and
    [delete](how-to-delete-licensee-data) this data
    whenever this is not needed for your business anymore.
