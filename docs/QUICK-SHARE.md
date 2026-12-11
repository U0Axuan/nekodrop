# Google Quick Share on Intel AC 3165

This is a **Quick Share-only** installation path for Intel Dual Band Wireless-AC 3165 (PCI\VEN_8086&DEV_3165).

The AC 3165 is not supported by nekodrop's AirDrop/AWDL radio backend. Do not add it to the AirDrop card catalog, register-proxy INF, or radio device-ID list. Quick Share does not need that radio takeover: the existing Quick Share bridge uses Windows' normal Wi-Fi interface for LAN transfer and Windows Bluetooth for BLE discovery / Bluetooth RFCOMM fallback.

## What the installer does

When no AirDrop-supported card is present and an AC 3165 is detected, install.ps1 selects Quick Share-only mode:

- Keeps the Intel Wi-Fi device bound to the installed Windows vendor driver.
- Does not sign, install, or bind the nekodrop AWDL/register-proxy driver.
- Does not install the nekodrop TAP adapter.
- Sets the AirDrop service mode to Off, while keeping the service available to the client.
- Enables the existing Quick Share module on first launch.
- Adds inbound TCP 53318 and UDP 5353 firewall rules limited to LocalSubnet.
- Preserves any pre-existing TAP adapter on uninstall; the AirDrop rollback tool does not take over the AC 3165.

If a supported AirDrop card is also present, the normal installation path takes precedence. The AC 3165 is never treated as an AirDrop-supported card.

## Requirements

- Windows has a working Intel AC 3165 driver and the Wi-Fi adapter is connected to a network.
- Windows has a working Bluetooth adapter with Bluetooth LE support, and Bluetooth is turned on. Intel AC 3165 integrates Bluetooth 4.2; it does not provide BLE Extended Advertising. The client therefore keeps the legacy connectable GATT advertisement path and logs whether extended advertising is available. Google notes that lack of BLE Extended Advertising can affect discovery on certain networks, so this path still needs physical validation.
- For the high-speed WIFI_LAN upgrade, the Android phone and PC must be reachable on the same local IPv4 network. Client isolation, guest Wi-Fi isolation, VPN routing, or firewall policy can prevent peer-to-peer connections.
- Windows Firewall must allow the nekodrop Quick Share rules on the local subnet. The installer does not open these ports to public networks.

The bridge can negotiate Bluetooth RFCOMM as a fallback, but Bluetooth-only transfers are slower and depend on the Android peer's negotiated transport. The normal high-speed path is the LAN upgrade.

## First-use steps

1. Install nekodrop normally. The installer detects 8086:3165 and chooses Quick Share-only mode automatically.
2. Start nekodrop. On a new Quick Share-only installation, the Quick Share module is enabled by default.
3. In nekodrop Settings → Sharing & relay, confirm **Google Quick Share** is enabled.
4. On Android, turn on Quick Share and temporarily set device visibility to **Everyone** for the first discovery test. Keep the phone unlocked and nearby.
5. Open nekodrop's nearby-device panel and allow it to look for devices.
6. Test both directions: send a file from Windows to Android, then use Android's system Share sheet → Quick Share to send a file back to Windows.

## What this mode does not provide

- It does not add AirDrop support to the AC 3165.
- It does not use or install a replacement Wi-Fi driver.
- It does not promise Wi-Fi Direct / hotspot transfers when the devices are on separate networks. The existing bridge advertises LAN candidates and negotiates Quick Share's Bluetooth fallback.
- Quick Share support remains experimental. Actual compatibility must be confirmed against physical Android devices and the installed Windows Bluetooth driver.

## Validation checklist

- [ ] Installer identifies 8086:3165 as Quick Share-only, not AirDrop-supported.
- [ ] Windows Wi-Fi remains connected before, during, and after nekodrop starts.
- [ ] Bluetooth LE readiness is reported by the Quick Share protocol.
- [ ] The log reports whether BLE Extended Advertising is supported; on AC 3165, confirm the legacy GATT advertising fallback starts successfully.
- [ ] Android can discover the PC from the native Quick Share UI.
- [ ] PC can discover Android.
- [ ] PC → Android file transfer succeeds over WIFI_LAN.
- [ ] Android → PC file transfer succeeds over WIFI_LAN.
- [ ] Bluetooth RFCOMM fallback is exercised separately where the peer offers it.
- [ ] Uninstall leaves any TAP adapter that existed before nekodrop untouched.
