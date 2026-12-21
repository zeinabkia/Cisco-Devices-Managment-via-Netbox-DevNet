# Cisco Automation - NetBox Plugin

A custom NetBox plugin for executing controlled Cisco switch interface operations directly from the NetBox web interface.

The plugin is designed to provide a simple and controlled interface for Help Desk and Network Engineering teams to perform predefined Cisco switch port operations without giving users access to arbitrary CLI commands.

---

## Features

The plugin currently supports the following operations:

* Show Run Interface
* Show Interface Status
* Shutdown interface
* No Shutdown interface
* Change Access VLAN
* Change Port Description

Users select the device, interface, and predefined action from the NetBox web interface.

For actions that require additional input, such as VLAN or Description, the plugin provides the corresponding input field.

---

## Architecture

```text
NetBox Web Interface
        |
        v
Cisco Automation Plugin
        |
        v
Django Form / View
        |
        v
Netmiko
        |
        v
SSH
        |
        v
Cisco Switch
```

The device information is retrieved from NetBox.

The plugin uses the device's Primary IPv4 address as the SSH destination.

Cisco SSH credentials are provided through environment variables and are not stored in the plugin source code.

---

* Network Inventory: NetBox
* Backend: Python
* Web Framework: Django
* Plugin: NetBox Plugin API
* SSH Automation: Netmiko
* SSH Library: Paramiko
* Template Engine: Jinja2
* Frontend: HTML / JavaScript

---

## Technology Stack

* NetBox
* Django
* Python
* Netmiko
* Paramiko
* Cisco IOS
* HTML
* JavaScript
* Git / GitHub

---

## Project Structure

```text
cisco_automation/
├── __init__.py
├── config.py
├── forms.py
├── urls.py
├── views.py
├── pyproject.toml
├── README.md
└── templates/
    └── cisco_automation/
        ├── index.html
```

---

## Installation Layout

The plugin source files should be installed in the NetBox plugin environment.
The exact installation paths depend on your NetBox deployment.

Cisco SSH credentials must be configured through environment variables:

- `CISCO_USERNAME`
- `CISCO_PASSWORD`

These credentials must not be committed to the repository.

---

## Supported Actions

### Show Run Interface

Retrieves the running configuration of the selected interface.

Example command:

```text
show running-config interface GigabitEthernet1/0/1
```

---

### Show Interface Status

Retrieves the operational status of the selected interface.

Example command:

```text
show interfaces Gi1/0/1 status
```

---

### Shutdown

Disables the selected switch interface.

Example configuration:

```text
interface GigabitEthernet1/0/1
 shutdown
```

---

### No Shutdown

Enables the selected switch interface.

Example configuration:

```text
interface GigabitEthernet1/0/1
 no shutdown
```

---

### Change VLAN

Changes the access VLAN of the selected interface.

Example:

```text
interface GigabitEthernet1/0/1
 switchport access vlan 100
```

VLAN values are validated between:

```text
1 - 4094
```

---

### Change Port Description

Changes the description of the selected interface.

Example:

```text
interface GigabitEthernet1/0/1
 description USER-PC
```

---

## Backend

The backend is implemented using Django views and Netmiko.

The plugin:

1. Receives the selected Device.
2. Receives the selected Interface.
3. Validates that the interface belongs to the selected device.
4. Reads the device Primary IPv4 address from NetBox.
5. Reads Cisco credentials from environment variables.
6. Establishes an SSH connection using Netmiko.
7. Executes the predefined operation.
8. Returns the command output to the NetBox interface.

The plugin does not provide an arbitrary CLI command field.

Only predefined and controlled actions can be executed.

---

## Frontend

The user interface is implemented as a NetBox-compatible Django template.

The interface provides:

* Device selection
* Interface selection
* Action selection
* VLAN input
* Description input
* Execute button
* Command output
* Error messages

Interfaces are loaded dynamically based on the selected device.

---

## Credentials

Cisco credentials are not stored inside the plugin source code.

The plugin reads the following environment variables:

```text
CISCO_USERNAME
CISCO_PASSWORD
```

Example:

```text
CISCO_USERNAME=<your-cisco-username>
CISCO_PASSWORD=<secret>
```
---

## NetBox Device Requirements

The selected NetBox device must have:

* Status set to Active
* A Primary IPv4 address
* Network connectivity from the NetBox server to the Cisco device
* SSH enabled on the Cisco device
* Valid Cisco credentials configured on the NetBox server

The plugin uses the NetBox device's Primary IPv4 address as the SSH target.

---

## Installation

Clone the repository:

```bash
git clone https://github.com/zeinabkia/Cisco-Devices-Managment-via-Netbox-DevNet.git
```

Copy or install the plugin into the NetBox environment.

For development, the plugin can be installed in editable mode:

```bash
pip install -e .
```

Enable the plugin in NetBox configuration:

```python
PLUGINS = [
    "cisco_automation",
]
```

Restart NetBox:

```bash
Restart the NetBox service using your deployment method.
```

If RQ workers are used for related tasks:

```bash
Restart the NetBox service using your deployment method.-rq
```

---

## Configuration

Cisco credentials should be configured outside of the Git repository.

Example environment file:

```ini
CISCO_USERNAME=<your-cisco-username>
CISCO_PASSWORD=<secret>
```

The environment file should have restricted permissions and should never be committed to Git.

Example:

```bash
sudo chmod 600 /etc/netbox/cisco-credentials.env
```

---

## Security Considerations

This plugin is intentionally designed around controlled operations.

### No Arbitrary CLI

Users cannot enter arbitrary Cisco CLI commands.

Only predefined actions exposed by the plugin can be executed.

### Credentials

Cisco credentials are retrieved from environment variables.

They are not hard-coded in Python source files.

### Git Security

The repository must not contain:

* Passwords
* API tokens
* SSH private keys
* Secret files
* Production credential files
* Sensitive configuration files

The project `.gitignore` excludes common secret and generated files.

### Input Validation

VLAN values are validated against the valid VLAN range:

```text
1 - 4094
```

The selected interface is also validated against the selected device before execution.

---

## Example Workflow

A typical operation looks like this:

```text
1. User opens Cisco Automation in NetBox
                |
                v
2. Selects Cisco device
                |
                v
3. Selects interface
                |
                v
4. Selects predefined action
                |
                v
5. Provides VLAN/Description if required
                |
                v
6. Clicks Execute
                |
                v
7. NetBox connects to Cisco using Netmiko
                |
                v
8. Cisco command is executed
                |
                v
9. Output is displayed in NetBox
```

---

## Versions

* Netmiko 4.8.0
* Paramiko 3.5.1

---
## NetBox Main Navigation Menu Integration

### Overview

The Cisco Automation plugin is integrated into the main NetBox navigation menu under the **Plugins** dropdown. This provides users with direct access to the Cisco Automation interface without navigating through the default plugin management page.

### Features

- Adds a **Cisco Automation** menu item to the main NetBox navigation menu.
- Redirects users to the plugin's main interface.
- Uses NetBox's built-in plugin navigation mechanism.
- Preserves the existing NetBox plugin management menu.

### Implementation

The navigation menu item is defined in `navigation.py`:

```python
from netbox.plugins import PluginMenuItem

menu_items = (
    PluginMenuItem(
        link="plugins:cisco_automation:index",
        link_text="Cisco Automation",
        auth_required=True,
    ),
)
```

The menu item references the plugin's index URL using Django's URL name resolution.

### Access URL

The Cisco Automation interface is available at:

`https://<your-netbox-domain>/plugins/cisco-automation/`

### Verification

The following checks were performed:

- Verified that the custom menu item is registered in the NetBox plugin registry.
- Confirmed that the menu item resolves to `/plugins/cisco-automation/`.
- Verified that the item is accessible through the main **Plugins** dropdown menu.

---
