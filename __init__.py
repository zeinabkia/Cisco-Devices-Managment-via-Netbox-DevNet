from netbox.plugins import PluginConfig


class CiscoAutomationConfig(PluginConfig):
    name = "cisco_automation"
    verbose_name = "Cisco Automation"
    description = "Execute controlled Cisco port actions from NetBox"
    version = "0.1"
    author = "Rahkar"
    base_url = "cisco-automation"


config = CiscoAutomationConfig
