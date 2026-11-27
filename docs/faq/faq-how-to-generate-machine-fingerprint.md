---
layout: post
title: How to Generate a Machine ID or Fingerprint
parent: FAQ & Troubleshooting
nav_order: 5
description: "Free machine ID generator that runs in your browser, with commands to read the machine ID on Windows, macOS and Linux, and Python examples."
permalink: faq-how-to-generate-machine-fingerprint
faq_category: Licensing models
---

{{ page.title }}
=============

In the digital age, the ability to uniquely identify a machine is critical for various applications, from software *licensing to security*. This unique identifier, often referred to as a machine ID or fingerprint, helps distinguish one device from another. Here’s an overview of the methods and best practices for generating a machine ID or fingerprint.

## Machine ID Generator

Turn one or more machine identifiers into a SHA-256 fingerprint. The calculation runs in your browser, and the values you enter are not sent anywhere.

**1. Read an identifier on the machine you want to identify**

- **Windows (PowerShell):** `(Get-CimInstance Win32_ComputerSystemProduct).UUID`
- **macOS:** `ioreg -rd1 -c IOPlatformExpertDevice | grep IOPlatformUUID` (use the value in quotes)
- **Linux:** `cat /etc/machine-id`

**2. Generate the fingerprint**

<div id="mid-tool">
  <p><label for="mid-input">Machine identifiers, one per line</label><br>
  <textarea id="mid-input" rows="4" style="width:100%;font-family:monospace" autocomplete="off" spellcheck="false"></textarea></p>
  <p><label for="mid-salt">Product salt (optional, keeps IDs different between your products)</label><br>
  <input id="mid-salt" type="text" style="width:100%;font-family:monospace" autocomplete="off" spellcheck="false"></p>
  <p><button type="button" id="mid-run" class="btn btn-primary">Generate machine ID</button>
  <button type="button" id="mid-browser" class="btn">Fill in this browser's attributes</button></p>
  <p><label for="mid-output">Machine ID (SHA-256)</label><br>
  <input id="mid-output" type="text" style="width:100%;font-family:monospace" readonly></p>
  <p id="mid-status" role="status"></p>
</div>
<script>
(function () {
  var byId = function (id) { return document.getElementById(id); };
  var say = function (text) { byId("mid-status").textContent = text; };
  var clear = function () { byId("mid-output").value = ""; say(""); };
  byId("mid-input").addEventListener("input", clear);
  byId("mid-salt").addEventListener("input", clear);
  byId("mid-browser").addEventListener("click", function () {
    byId("mid-input").value = [navigator.userAgent, navigator.language, navigator.hardwareConcurrency, screen.width + "x" + screen.height, screen.colorDepth, Intl.DateTimeFormat().resolvedOptions().timeZone].join("\n");
    clear();
    say("Browser attributes are for demonstration: they change with updates and settings and are shared by many devices. Do not use them to lock a license.");
  });
  byId("mid-run").addEventListener("click", function () {
    var parts = byId("mid-input").value.split("\n").map(function (line) { return line.trim().toLowerCase(); }).filter(Boolean).sort();
    clear();
    if (!parts.length) { say("Enter at least one identifier."); return; }
    if (!window.crypto || !window.crypto.subtle) { say("This browser cannot calculate SHA-256 here. Open the page over HTTPS in a current browser."); return; }
    var data = new TextEncoder().encode([byId("mid-salt").value.trim()].concat(parts).join("\n"));
    window.crypto.subtle.digest("SHA-256", data).then(function (hash) {
      byId("mid-output").value = Array.from(new Uint8Array(hash)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    });
  });
})();
</script>

**3. Calculate the same value in your application**

The generator trims and lowercases each line, drops empty lines, sorts the lines, puts the salt first (an empty line if you use none), joins everything with a newline and hashes the UTF-8 bytes with SHA-256. In Python:

{: .code-example .ml-5 .code-header }
```python
import hashlib

def machine_id(identifiers, salt=""):
    parts = sorted(p.strip().lower() for p in identifiers if p.strip())
    data = "\n".join([salt.strip()] + parts)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()
```
{: .ml-5 }

With the [Node-Locked](node-locked) licensing model, your application passes this value as the `nodeSecret` validation parameter.

Virtual machine and disk image clones can share these identifiers, and reinstalling the operating system can change them, so give your customers a way to move a license.

## What is a Machine ID or Fingerprint?

A machine ID or fingerprint is a unique identifier assigned to a specific device. It can be used for various purposes, such as:

- **Software licensing:** Ensuring that software runs on authorized machines.
- **Security:** Identifying and authenticating devices in a network.
- **Tracking and analytics:** Monitoring device usage patterns.

## Methods for Generating Machine ID

Several methods can be used to generate a machine ID. Each method varies in complexity and the type of information it uses. Here are the most common approaches:

### 1. Hardware-Based Identification

Hardware-based identification relies on unique hardware components to generate a machine ID. Commonly used hardware identifiers include:

- **MAC Address:** The Media Access Control (MAC) address is a unique identifier assigned to network interfaces. It is commonly used because it is unique to each network card.

{: .code-example .ml-5 .code-header }
```python
import uuid
mac_address = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) for elements in range(0, 2*6, 2)][::-1])
```
{: .ml-5 }

- **CPU Serial Number:** Some processors have a unique serial number that can be accessed programmatically.
- **Hard Drive Serial Number:** Hard drives have unique serial numbers that can be used to identify a machine.

These hardware-based identifiers are generally stable and difficult to spoof, making them reliable for generating machine IDs.

### 2. Software-Based Identification

Software-based identification uses system information and configurations to generate a unique identifier. This method often combines several parameters to create a fingerprint:

- **Operating System Details:** Information such as OS version, build number, and kernel version
- **Installed Software:** Specific installed applications or their versions can be part of the fingerprint.
- **Configuration Files:** Unique configuration settings or custom configurations.

Here’s a simple example of generating a software-based machine ID using Python:

{: .code-example .ml-5 .code-header }
```python
import platform
import hashlib

def generate_machine_id():
    os_info = platform.platform()
    node_name = platform.node()
    processor_info = platform.processor()
    unique_string = os_info + node_name + processor_info
    machine_id = hashlib.sha256(unique_string.encode()).hexdigest()
    return machine_id

machine_id = generate_machine_id()
print("Machine ID:", machine_id)
```
{: .ml-5 }

### 3. Combined Approach

A more robust approach combines both hardware and software identifiers. This method enhances the uniqueness and reliability of the machine ID. Here’s an example:

{: .code-example .ml-5 .code-header }
```python
import platform
import hashlib
import uuid

def get_mac_address():
    mac = uuid.getnode()
    return ':'.join(['{:02x}'.format((mac >> elements) & 0xff) for elements in range(0, 2*6, 2)][::-1])

def generate_combined_machine_id():
    os_info = platform.platform()
    node_name = platform.node()
    processor_info = platform.processor()
    mac_address = get_mac_address()
    unique_string = os_info + node_name + processor_info + mac_address
    combined_machine_id = hashlib.sha256(unique_string.encode()).hexdigest()
    return combined_machine_id

combined_machine_id = generate_combined_machine_id()
print("Combined Machine ID:", combined_machine_id)
```
{: .ml-5 }

### 4. Cloud-Based Identification

For cloud environments, machine IDs can be generated using cloud-specific metadata such as:

- **Instance ID:** Unique identifier provided by the cloud provider for each virtual machine instance.
- **Region and Zone:** Geographic location and zone information of the cloud instance.
- **Instance Type:** Specific type or configuration of the cloud instance.

Here’s an example using AWS to generate a machine ID:

{: .code-example .ml-5 .code-header }
```python
import boto3
import hashlib

def generate_aws_machine_id():
    ec2 = boto3.client('ec2')
    instance_id = ec2.describe_instances()['Reservations'][0]['Instances'][0]['InstanceId']
    instance_type = ec2.describe_instances()['Reservations'][0]['Instances'][0]['InstanceType']
    availability_zone = ec2.describe_instances()['Reservations'][0]['Instances'][0]['Placement']['AvailabilityZone']
    unique_string = instance_id + instance_type + availability_zone
    machine_id = hashlib.sha256(unique_string.encode()).hexdigest()
    return machine_id

aws_machine_id = generate_aws_machine_id()
print("AWS Machine ID:", aws_machine_id)
```
{: .ml-5 }

## Best Practices for Generating Machine IDs

When generating machine IDs, it is important to follow best practices to ensure reliability, security, and privacy:

1. **Use Multiple Parameters:** Combine several hardware and software parameters to increase uniqueness and robustness.
2. **Hash Sensitive Information:** Use hashing algorithms like SHA-256 to protect sensitive information.
3. **Avoid Easily Spoofable Data:** Do not rely on easily changeable parameters, such as the hostname or IP address alone, as these can be easily modified.
4. **Handle Variability:** Be prepared for variability in parameters, especially in environments where hardware or configurations can change. Implement mechanisms to update the machine ID without breaking functionality.
5. **Respect User Privacy:** Ensure that the generation of machine IDs complies with privacy regulations and does not expose personal information.
6. **Secure Storage:** Store the machine ID securely to prevent unauthorized access or tampering. Use encryption if necessary.
7. **Consistency Across Sessions:** Ensure that the machine ID remains consistent across different sessions and reboots unless there is a significant hardware or configuration change.

## Machine ID & Fingerprint Libraries

Both the hardware-based and software-based approaches to generating a machine ID require a unique instance UUID or fingerprint.
You can generate UUIDs based on your needs, chosen programming language, and environment specifics.

Below are some third-party libraries that simplify the generation of a unique fingerprint.

- Linux: <a href="https://www.commandlinux.com/man-page/man5/machine-id.5.html" target="_blank" rel="noopener nofollow" class="external-link">machine-id</a>
- Java: <a href="https://github.com/oshi/oshi" target="_blank" rel="noopener nofollow" class="external-link">oshi/oshi</a>
- Java: <a href="https://github.com/f4b6a3/uuid-creator" target="_blank" rel="noopener nofollow" class="external-link">f4b6a3/uuid-creator</a>
- JavaScript: <a href="https://github.com/fingerprintjs/fingerprintjs" target="_blank" rel="noopener nofollow" class="external-link">fingerprintjs/fingerprintjs</a>
- JavaScript: <a href="https://github.com/jackspirou/clientjs" target="_blank" rel="noopener nofollow" class="external-link">jackspirou/clientjs</a>
- JavaScript: <a href="https://github.com/Song-Li/cross_browser" target="_blank" rel="noopener nofollow" class="external-link">Song-Li/cross_browser</a>
- JavaScript/NodeJS: <a href="https://github.com/automation-stack/node-machine-id" target="_blank" rel="noopener nofollow" class="external-link">automation-stack/node-machine-id</a>
- C#: <a href="https://github.com/davcs86/csharp-uhwid" target="_blank" rel="noopener nofollow" class="external-link">davcs86/csharp-uhwid</a>
- C#: <a href="https://github.com/melchiork/Fingerprinty" target="_blank" rel="noopener nofollow" class="external-link">melchiork/Fingerprinty</a>
- C++: <a href="https://github.com/Tarik02/machineid" target="_blank" rel="noopener nofollow" class="external-link">Tarik02/machineid</a>
- PHP: <a href="https://github.com/matomo-org/device-detector" target="_blank" rel="noopener nofollow" class="external-link">matomo-org/device-detector</a>
- Python: <a href="https://github.com/thinkwelltwd/device_detector" target="_blank" rel="noopener nofollow" class="external-link">thinkwelltwd/device_detector</a>
- Golang: <a href="https://github.com/denisbrodbeck/machineid" target="_blank" rel="noopener nofollow" class="external-link">denisbrodbeck/machineid</a>
- Rust: <a href="https://github.com/Taptiive/machineid-rs" target="_blank" rel="noopener nofollow" class="external-link">Taptiive/machineid-rs</a>

## Conclusion

Generating a machine ID or fingerprint is essential for a variety of applications, from software licensing to security. By leveraging hardware-based, software-based, or combined approaches, you can create a unique and reliable identifier for each device. Follow best practices to ensure the integrity, security, and privacy of the machine ID, making it a robust tool for your specific needs.
