#!/usr/bin/env python3
"""
Samsung TV Network Discovery
Discovers Samsung TVs on the local network using SSDP protocol
"""

import socket
import struct
import time
from typing import List, Dict, Optional

class SamsungTVDiscovery:
    SSDP_ADDR = "239.255.255.250"
    SSDP_PORT = 1900
    SSDP_MX = 2
    SSDP_ST = "urn:samsung.com:device:RemoteControlReceiver:1"

    def __init__(self):
        self.discovered_devices = []

    def discover(self, timeout: int = 5) -> List[Dict[str, str]]:
        """
        Discover Samsung TVs on the local network

        Args:
            timeout: Discovery timeout in seconds

        Returns:
            List of discovered devices with their details
        """
        # Create UDP socket for SSDP
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(timeout)

        # Prepare SSDP M-SEARCH message
        ssdp_request = (
            f"M-SEARCH * HTTP/1.1\r\n"
            f"HOST: {self.SSDP_ADDR}:{self.SSDP_PORT}\r\n"
            f"MAN: \"ssdp:discover\"\r\n"
            f"MX: {self.SSDP_MX}\r\n"
            f"ST: {self.SSDP_ST}\r\n"
            f"\r\n"
        )

        # Also search for generic UPnP devices
        generic_request = (
            f"M-SEARCH * HTTP/1.1\r\n"
            f"HOST: {self.SSDP_ADDR}:{self.SSDP_PORT}\r\n"
            f"MAN: \"ssdp:discover\"\r\n"
            f"MX: {self.SSDP_MX}\r\n"
            f"ST: ssdp:all\r\n"
            f"\r\n"
        )

        discovered = []

        try:
            # Send SSDP discovery requests
            sock.sendto(ssdp_request.encode(), (self.SSDP_ADDR, self.SSDP_PORT))
            time.sleep(0.5)
            sock.sendto(generic_request.encode(), (self.SSDP_ADDR, self.SSDP_PORT))

            # Collect responses
            end_time = time.time() + timeout
            while time.time() < end_time:
                try:
                    data, addr = sock.recvfrom(65507)
                    response = data.decode('utf-8', errors='ignore')

                    # Check if this is a Samsung device
                    if 'samsung' in response.lower():
                        device_info = self._parse_ssdp_response(response, addr[0])
                        if device_info and device_info not in discovered:
                            discovered.append(device_info)
                            print(f"Found Samsung TV: {device_info['name']} at {device_info['ip']}")
                except socket.timeout:
                    break
                except Exception as e:
                    print(f"Error receiving SSDP response: {e}")

        except Exception as e:
            print(f"Error during discovery: {e}")
        finally:
            sock.close()

        self.discovered_devices = discovered
        return discovered

    def _parse_ssdp_response(self, response: str, ip: str) -> Optional[Dict[str, str]]:
        """Parse SSDP response and extract device information"""
        lines = response.split('\r\n')
        device_info = {
            'ip': ip,
            'name': 'Samsung TV',
            'location': '',
            'server': '',
            'usn': ''
        }

        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().upper()
                value = value.strip()

                if key == 'LOCATION':
                    device_info['location'] = value
                elif key == 'SERVER':
                    device_info['server'] = value
                elif key == 'USN':
                    device_info['usn'] = value

        return device_info if device_info['location'] or device_info['server'] else None

    def find_tvs_by_port_scan(self, network_prefix: str = "192.168.1") -> List[Dict[str, str]]:
        """
        Alternative discovery method using port scanning
        Scans common Samsung TV ports (8001, 8002)

        Args:
            network_prefix: Network prefix to scan (e.g., "192.168.1")

        Returns:
            List of discovered TVs
        """
        print(f"Scanning network {network_prefix}.0/24 for Samsung TVs...")
        discovered = []
        samsung_ports = [8001, 8002]  # Common Samsung TV ports

        for i in range(1, 255):
            ip = f"{network_prefix}.{i}"
            for port in samsung_ports:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.1)
                try:
                    result = sock.connect_ex((ip, port))
                    if result == 0:
                        device_info = {
                            'ip': ip,
                            'port': port,
                            'name': f'Samsung TV at {ip}',
                            'location': f'http://{ip}:{port}'
                        }
                        if device_info not in discovered:
                            discovered.append(device_info)
                            print(f"Found potential Samsung TV at {ip}:{port}")
                except:
                    pass
                finally:
                    sock.close()

        return discovered


if __name__ == "__main__":
    print("Discovering Samsung TVs on the network...")
    discovery = SamsungTVDiscovery()

    # Try SSDP discovery first
    devices = discovery.discover(timeout=5)

    if not devices:
        print("\nNo devices found via SSDP. Trying port scan...")
        devices = discovery.find_tvs_by_port_scan()

    if devices:
        print(f"\n Found {len(devices)} Samsung TV(s):")
        for i, device in enumerate(devices, 1):
            print(f"{i}. {device['name']} at {device['ip']}")
    else:
        print("\nNo Samsung TVs found on the network.")
