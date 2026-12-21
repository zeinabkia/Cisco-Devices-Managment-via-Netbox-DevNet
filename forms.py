from django import forms
from dcim.models import Device, Interface


class CiscoPortActionForm(forms.Form):
    device = forms.ModelChoiceField(
        queryset=Device.objects.filter(status="active").order_by("name"),
        label="Device",
    )

    interface = forms.ModelChoiceField(
        queryset=Interface.objects.none(),
        label="Interface",
    )

    action = forms.ChoiceField(
        choices=[
            ("shutdown", "Shutdown"),
            ("no_shutdown", "No Shutdown"),
            ("change_vlan", "Change VLAN"),
            ("change_description", "Change Port Description"),
            ("show_run_interface", "Show Run Interface"),
            ("show_int_status", "Show Int Status"),
        ],
        label="Action",
    )

    vlan = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=4094,
        label="VLAN",
    )

    description = forms.CharField(
        required=False,
        max_length=255,
        label="Description",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.is_bound and self.data.get("device"):
            try:
                device_id = int(self.data.get("device"))

                self.fields["interface"].queryset = (
                    Interface.objects
                    .filter(device_id=device_id)
                    .order_by("name")
                )

            except (TypeError, ValueError):
                pass
