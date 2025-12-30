#!/usr/bin/env python3
"""
Samsung TV Screensaver Setup
Main application to find Samsung TV and configure screensaver with silver decorative frame
"""

import sys
import time
from samsung_tv_discovery import SamsungTVDiscovery
from samsung_tv_controller import SamsungTVController


def main():
    print("=" * 60)
    print("Samsung TV Screensaver Setup")
    print("Silver Decorative Frame Configuration")
    print("=" * 60)
    print()

    # Step 1: Discover Samsung TVs
    print("[1/3] Discovering Samsung TVs on the network...")
    print()

    discovery = SamsungTVDiscovery()
    devices = discovery.discover(timeout=5)

    if not devices:
        print("No devices found via SSDP. Trying alternative discovery...")
        print()

        # Try different common network prefixes
        network_prefixes = ["192.168.1", "192.168.0", "10.0.0", "192.168.2"]

        for prefix in network_prefixes:
            print(f"Scanning {prefix}.0/24...")
            devices = discovery.find_tvs_by_port_scan(network_prefix=prefix)
            if devices:
                break

    if not devices:
        print("\n❌ No Samsung TVs found on the network.")
        print("\nTroubleshooting:")
        print("1. Make sure your TV is powered on")
        print("2. Ensure the TV is connected to the same network")
        print("3. Check that your firewall allows network discovery")
        print("4. You can manually specify the TV IP:")
        print("   python main.py <TV_IP_ADDRESS>")
        sys.exit(1)

    # Step 2: Select TV
    print("\n" + "=" * 60)
    print(f"[2/3] Found {len(devices)} Samsung TV(s):")
    print("=" * 60)

    for i, device in enumerate(devices, 1):
        print(f"{i}. {device['name']} at {device['ip']}")

    selected_tv = None

    if len(devices) == 1:
        selected_tv = devices[0]
        print(f"\nAutomatically selected: {selected_tv['name']} at {selected_tv['ip']}")
    else:
        while True:
            try:
                choice = input(f"\nSelect TV (1-{len(devices)}): ")
                index = int(choice) - 1
                if 0 <= index < len(devices):
                    selected_tv = devices[index]
                    break
                else:
                    print("Invalid selection. Please try again.")
            except (ValueError, KeyboardInterrupt):
                print("\nSetup cancelled.")
                sys.exit(0)

    # Step 3: Connect and configure
    print("\n" + "=" * 60)
    print("[3/3] Configuring screensaver with silver decorative frame...")
    print("=" * 60)
    print()

    tv_ip = selected_tv['ip']

    # Determine the best port to use
    port = selected_tv.get('port', 8002)
    if port not in [8001, 8002]:
        port = 8002  # Default to secure WebSocket

    controller = SamsungTVController(tv_ip, selected_tv['name'], port=port)

    # Try to connect
    print(f"Connecting to {selected_tv['name']}...")
    print()
    print("⚠️  Please check your TV screen:")
    print("   If you see a connection request, please ALLOW it.")
    print()

    connected = False

    # Try port 8002 (wss) first
    if controller.connect():
        connected = True
    elif port != 8001:
        # Try port 8001 (ws) as fallback
        print("Trying alternative port...")
        controller = SamsungTVController(tv_ip, selected_tv['name'], port=8001)
        if controller.connect():
            connected = True

    if not connected:
        print("\n❌ Failed to connect to TV")
        print("\nTroubleshooting:")
        print("1. Make sure you allowed the connection on your TV")
        print("2. Check that the TV's network settings allow remote control")
        print("3. Try running the script again")
        sys.exit(1)

    print("\n✅ Connected successfully!")
    print()

    # Configure the screensaver with silver decorative frame
    print("Setting up screensaver with silver decorative frame...")
    print()

    # Enable Art Mode and set frame
    success = controller.set_frame_style(frame_type="modern", color="silver")

    if success:
        print("✅ Screensaver configured successfully!")
        print()
        print("Configuration:")
        print("  - Art Mode: Enabled")
        print("  - Frame Type: Decorative")
        print("  - Frame Color: Silver")
        print()
        print("Your Samsung TV will now display artwork with a")
        print("beautiful silver decorative frame when idle.")
    else:
        print("⚠️  Configuration attempted.")
        print()
        print("Note: The exact Art Mode settings depend on your TV model.")
        print("For The Frame TVs, you can fine-tune the frame settings using")
        print("the SmartThings app or the TV's Art Mode menu.")

    # Cleanup
    time.sleep(2)
    controller.disconnect()

    print()
    print("=" * 60)
    print("Setup complete!")
    print("=" * 60)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Manual IP provided
        tv_ip = sys.argv[1]
        print("=" * 60)
        print("Samsung TV Screensaver Setup")
        print("Silver Decorative Frame Configuration")
        print("=" * 60)
        print()
        print(f"Using manually specified IP: {tv_ip}")
        print()

        controller = SamsungTVController(tv_ip, "Samsung TV")

        print("⚠️  Please check your TV screen:")
        print("   If you see a connection request, please ALLOW it.")
        print()

        if controller.connect():
            print("✅ Connected successfully!")
            print()
            controller.set_frame_style(frame_type="modern", color="silver")
            time.sleep(2)
            controller.disconnect()
            print("\n✅ Setup complete!")
        else:
            print("❌ Failed to connect to TV")
            sys.exit(1)
    else:
        main()
