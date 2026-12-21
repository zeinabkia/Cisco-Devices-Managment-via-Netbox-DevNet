import os

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from dcim.models import Interface
from netmiko import ConnectHandler

from .forms import CiscoPortActionForm


@login_required
def index(request):
    result = None
    error = None

    form = CiscoPortActionForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        device = form.cleaned_data["device"]
        interface = form.cleaned_data["interface"]
        action = form.cleaned_data["action"]
        vlan = form.cleaned_data["vlan"]
        description = form.cleaned_data["description"]

        if interface.device_id != device.id:
            error = "Selected interface does not belong to the selected device."

        elif not device.primary_ip4:
            error = "The selected device has no Primary IPv4 address."

        else:
            host = str(device.primary_ip4.address).split("/")[0]

            username = os.environ.get("CISCO_USERNAME")
            password = os.environ.get("CISCO_PASSWORD")

            if not username or not password:
                error = "Cisco SSH credentials are not configured."

            else:
                connection = None

                try:
                    connection = ConnectHandler(
                        device_type="cisco_ios",
                        host=host,
                        username=username,
                        password=password,
                        conn_timeout=15,
                        auth_timeout=15,
                        banner_timeout=15,
                    )

                    # ---------------------------------------------------------
                    # SHOW RUN INTERFACE
                    # ---------------------------------------------------------
                    if action == "show_run_interface":
                        command = (
                            f"show running-config interface {interface.name}"
                        )

                        result = connection.send_command(
                            command,
                            read_timeout=30,
                        )

                    # ---------------------------------------------------------
                    # SHOW INTERFACE STATUS
                    # Example:
                    # show interfaces Gi1/0/1 status
                    # ---------------------------------------------------------
                    elif action == "show_int_status":
                        interface_name = interface.name

                        if interface_name.startswith("GigabitEthernet"):
                            short_name = interface_name.replace(
                                "GigabitEthernet",
                                "Gi",
                                1,
                            )

                        elif interface_name.startswith("FastEthernet"):
                            short_name = interface_name.replace(
                                "FastEthernet",
                                "Fa",
                                1,
                            )

                        elif interface_name.startswith("TenGigabitEthernet"):
                            short_name = interface_name.replace(
                                "TenGigabitEthernet",
                                "Te",
                                1,
                            )

                        else:
                            short_name = interface_name

                        command = f"show interfaces {short_name} status"

                        result = connection.send_command(
                            command,
                            read_timeout=30,
                        )

                    # ---------------------------------------------------------
                    # SHUTDOWN
                    # ---------------------------------------------------------
                    elif action == "shutdown":
                        result = connection.send_config_set(
                            [
                                f"interface {interface.name}",
                                "shutdown",
                            ]
                        )

                    # ---------------------------------------------------------
                    # NO SHUTDOWN
                    # ---------------------------------------------------------
                    elif action == "no_shutdown":
                        result = connection.send_config_set(
                            [
                                f"interface {interface.name}",
                                "no shutdown",
                            ]
                        )

                    # ---------------------------------------------------------
                    # CHANGE VLAN
                    # ---------------------------------------------------------
                    elif action == "change_vlan":
                        if vlan is None:
                            error = "VLAN is required for Change VLAN."

                        else:
                            result = connection.send_config_set(
                                [
                                    f"interface {interface.name}",
                                    f"switchport access vlan {vlan}",
                                ]
                            )

                    # ---------------------------------------------------------
                    # CHANGE PORT DESCRIPTION
                    # ---------------------------------------------------------
                    elif action == "change_description":
                        if description is None or not description.strip():
                            error = "Description is required."

                        else:
                            clean_description = description.strip()

                            result = connection.send_config_set(
                                [
                                    f"interface {interface.name}",
                                    f"description {clean_description}",
                                ]
                            )

                except Exception as exc:
                    error = f"SSH execution failed: {exc}"

                finally:
                    if connection:
                        connection.disconnect()

    return render(
        request,
        "cisco_automation/index.html",
        {
            "form": form,
            "result": result,
            "error": error,
        },
    )


@login_required
def interfaces(request):
    device_id = request.GET.get("device")

    if not device_id:
        return JsonResponse({"interfaces": []})

    interfaces = (
        Interface.objects
        .filter(device_id=device_id)
        .order_by("name")
        .values("id", "name")
    )

    return JsonResponse(
        {
            "interfaces": list(interfaces),
        }
    )
