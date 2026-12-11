# Xiaomi HyperOS Share on Intel AC 3165

This guide describes the LAN-share-only install path for Intel Dual Band Wireless-AC 3165 (`PCI\\VEN_8086&DEV_3165`) with Xiaomi / Redmi phones.

The AC 3165 is **not** an AirDrop/AWDL radio supported by nekodrop. It can still run nekodrop's LAN-based share protocols: Windows keeps its normal Intel Wi-Fi driver, and Xiaomi HyperOS Share communicates over the existing local network. No Wi-Fi driver replacement, AWDL radio takeover, or nekodrop TAP adapter is used.

## What the installer does

When the installer finds AC 3165 and no AirDrop-supported card, it selects LAN-share-only mode:

- Keeps the Intel Wi-Fi card bound to the installed Windows driver.
- Skips the AWDL/register-proxy driver, signing certificate, and TAP adapter.
- Keeps the AirDrop service mode Off; the NekoDrop client still starts for LAN sharing.
- Includes the Xiaomi Share module and enables it on first launch.
- Opens LAN-scoped firewall rules for Xiaomi mDNS discovery and the legacy QR receive fallback. Other LAN protocol rules remain available too.

The installer does not install Xiaomi's official Windows companion application. NekoDrop implements the Xiaomi HyperOS Share receiver and Lyra LAN client itself.

## Requirements

- Windows has a working Intel AC 3165 driver and is connected to the local network.
- The Xiaomi / Redmi phone and PC are on the same Wi-Fi / LAN and can reach each other. Guest-network client isolation, VLAN isolation, VPN routing, or firewall policies can block discovery or transfers.
- Xiaomi Share is enabled on the phone (Control Center or the phone's sharing settings).
- Sign in to the same Xiaomi account once in NekoDrop when prompted. The account is used by the newer Lyra path to authenticate the PC and publish its receive capability.

Bluetooth is not used by the Xiaomi Lyra LAN transfer path. The AC 3165 Bluetooth radio can remain under the normal Windows driver.

## First-use steps

1. Install NekoDrop using the AC 3165 LAN-share-only build.
2. On first launch, complete the Xiaomi account sign-in QR flow. This is a one-time account authorization, not a per-transfer pairing QR code.
3. Open NekoDrop Settings → Sharing & relay and confirm **Enable Xiaomi HyperOS Share** is on.
4. On the Redmi phone, enable **Xiaomi Share / 小米互传** and keep it enabled.
5. Keep both devices on the same local network. NekoDrop should discover the phone through Xiaomi Lyra mDNS and show it in the nearby-device list.
6. For **phone → PC**, open a file in the phone's File Manager, choose Share / Send, and select the PC entry (HyperOS may label it **我的笔记本**).
7. For **PC → phone**, select the discovered Xiaomi phone in NekoDrop's nearby-device list or the **Send to Xiaomi phone** action.

If the Lyra identity/receiver path is unavailable on a particular phone build, the older Xiaomi Share QR receiver remains as a receive-only compatibility fallback.

## Network and firewall

- Xiaomi Lyra discovery uses mDNS (UDP 5353).
- The legacy QR receiver listens on TCP 38181–38200.
- Lyra transfer sessions are initiated by NekoDrop to the phone's advertised local endpoint; keep outbound local-network traffic available.
- NekoDrop's inbound firewall rules are scoped to **LocalSubnet**, not public networks.

Both devices must be able to exchange local-network multicast/unicast traffic. If discovery fails, first check that both devices are on the same non-isolated subnet and that Windows Firewall has the NekoDrop Xiaomi Share discovery rule enabled.

## Validation checklist

- [ ] NekoDrop starts without starting the AirDrop radio engine.
- [ ] Windows WLAN stays connected to the original Wi-Fi network.
- [ ] Xiaomi account sign-in completes and is retained after restarting NekoDrop.
- [ ] Redmi K80 Ultra is discovered in NekoDrop's nearby-device list.
- [ ] The phone's native Xiaomi Share sheet lists the PC (possibly as **我的笔记本**).
- [ ] Phone → PC transfer completes and the received file opens correctly.
- [ ] PC → phone transfer completes and the received file opens correctly.
- [ ] Large-file transfer remains stable; compare SHA-256 hashes on both ends.
- [ ] The legacy QR receive fallback works if the Lyra receive identity is unavailable.

## Hardware validation status

The NekoDrop project documents successful Xiaomi Share / Lyra tests on Xiaomi 12S Ultra and Xiaomi 17 Pro Max. Redmi K80 Ultra with Android 16 has not yet been verified with this branch. Please treat the K80 Ultra test checklist above as required hardware validation, not as an already-passed result.
