
from netbox.plugins import PluginMenuItem

menu_items = (
    PluginMenuItem(
        link="plugins:cisco_automation:index",
        link_text="Cisco Automation",
        auth_required=True,
    ),
)
