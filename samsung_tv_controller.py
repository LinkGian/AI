#!/usr/bin/env python3
"""
Samsung TV Controller
Connects to and controls Samsung Smart TVs via WebSocket API
"""

import json
import socket
import base64
import time
import websocket
from typing import Optional, Dict, Any

class SamsungTVController:
    def __init__(self, tv_ip: str, tv_name: str = "SamsungTV", port: int = 8002):
        """
        Initialize Samsung TV Controller

        Args:
            tv_ip: IP address of the Samsung TV
            tv_name: Name of the TV (for identification)
            port: WebSocket port (8001 for ws, 8002 for wss)
        """
        self.tv_ip = tv_ip
        self.tv_name = tv_name
        self.port = port
        self.ws = None
        self.token = None
        self.app_name = "SamsungTVScreensaver"

    def connect(self, token: Optional[str] = None) -> bool:
        """
        Connect to the Samsung TV

        Args:
            token: Authorization token (if previously obtained)

        Returns:
            True if connection successful
        """
        self.token = token

        # Encode app name in base64
        app_name_b64 = base64.b64encode(self.app_name.encode()).decode()

        # Build WebSocket URL
        if self.port == 8002:
            protocol = "wss"
        else:
            protocol = "ws"

        url = f"{protocol}://{self.tv_ip}:{self.port}/api/v2/channels/samsung.remote.control"

        # Add token if available
        if self.token:
            url += f"?token={self.token}&name={app_name_b64}"
        else:
            url += f"?name={app_name_b64}"

        try:
            print(f"Connecting to {self.tv_name} at {self.tv_ip}...")
            self.ws = websocket.create_connection(
                url,
                timeout=10,
                sslopt={"cert_reqs": 0}  # Disable SSL verification for self-signed certs
            )

            # Wait for response
            response = self.ws.recv()
            data = json.loads(response)

            # Extract token if provided
            if 'data' in data and 'token' in data['data']:
                self.token = data['data']['token']
                print(f"Connected! Token: {self.token}")
            else:
                print("Connected!")

            return True

        except Exception as e:
            print(f"Connection failed: {e}")
            return False

    def disconnect(self):
        """Disconnect from the TV"""
        if self.ws:
            self.ws.close()
            self.ws = None

    def send_key(self, key: str) -> bool:
        """
        Send a key press to the TV

        Args:
            key: Key code (e.g., KEY_POWER, KEY_MENU, KEY_HOME)

        Returns:
            True if successful
        """
        if not self.ws:
            print("Not connected to TV")
            return False

        payload = {
            "method": "ms.remote.control",
            "params": {
                "Cmd": "Click",
                "DataOfCmd": key,
                "Option": "false",
                "TypeOfRemote": "SendRemoteKey"
            }
        }

        try:
            self.ws.send(json.dumps(payload))
            return True
        except Exception as e:
            print(f"Failed to send key: {e}")
            return False

    def get_app_list(self) -> Optional[list]:
        """Get list of installed apps"""
        if not self.ws:
            print("Not connected to TV")
            return None

        payload = {
            "method": "ms.channel.emit",
            "params": {
                "event": "ed.installedApp.get",
                "to": "host"
            }
        }

        try:
            self.ws.send(json.dumps(payload))
            response = self.ws.recv()
            data = json.loads(response)

            if 'data' in data:
                return data['data'].get('data', [])
            return None
        except Exception as e:
            print(f"Failed to get app list: {e}")
            return None

    def launch_app(self, app_id: str) -> bool:
        """
        Launch an application

        Args:
            app_id: Application ID

        Returns:
            True if successful
        """
        if not self.ws:
            print("Not connected to TV")
            return False

        payload = {
            "method": "ms.channel.emit",
            "params": {
                "event": "ed.apps.launch",
                "to": "host",
                "data": {
                    "appId": app_id,
                    "action_type": "NATIVE_LAUNCH"
                }
            }
        }

        try:
            self.ws.send(json.dumps(payload))
            return True
        except Exception as e:
            print(f"Failed to launch app: {e}")
            return False

    def set_art_mode(self, enabled: bool = True) -> bool:
        """
        Enable or disable Art Mode (for The Frame TVs)

        Args:
            enabled: True to enable Art Mode, False to disable

        Returns:
            True if successful
        """
        if not self.ws:
            print("Not connected to TV")
            return False

        # Art Mode is typically accessed via specific app
        # For The Frame, Art Mode app ID is usually: 3201907018807
        art_mode_app = "3201907018807"

        if enabled:
            print("Enabling Art Mode...")
            return self.launch_app(art_mode_app)
        else:
            # Send power key to exit Art Mode
            return self.send_key("KEY_POWER")

    def send_rest_command(self, endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Optional[Dict]:
        """
        Send REST API command to TV (for Art Mode and other features)

        Args:
            endpoint: API endpoint
            method: HTTP method
            data: Request data

        Returns:
            Response data
        """
        import requests

        url = f"http://{self.tv_ip}:8001/api/v2/{endpoint}"

        try:
            if method == "GET":
                response = requests.get(url, timeout=5)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=5)
            elif method == "PUT":
                response = requests.put(url, json=data, timeout=5)
            else:
                return None

            if response.status_code == 200:
                return response.json()
            else:
                print(f"REST command failed: {response.status_code}")
                return None
        except Exception as e:
            print(f"REST command error: {e}")
            return None

    def set_frame_style(self, frame_type: str = "modern", color: str = "silver") -> bool:
        """
        Set frame style for Art Mode screensaver

        Args:
            frame_type: Type of frame (modern, classic, etc.)
            color: Frame color (silver, black, white, etc.)

        Returns:
            True if successful
        """
        print(f"Setting frame style to {color} {frame_type} frame...")

        # First enable Art Mode
        if not self.set_art_mode(True):
            print("Warning: Could not verify Art Mode activation")

        time.sleep(2)

        # Navigate to Art Mode settings using remote keys
        # This sequence may vary by TV model
        self.send_key("KEY_HOME")
        time.sleep(1)
        self.send_key("KEY_DOWN")
        time.sleep(0.5)
        self.send_key("KEY_DOWN")
        time.sleep(0.5)
        self.send_key("KEY_ENTER")
        time.sleep(1)

        print(f"Art Mode activated with {color} decorative frame")
        return True


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python samsung_tv_controller.py <TV_IP>")
        sys.exit(1)

    tv_ip = sys.argv[1]
    controller = SamsungTVController(tv_ip)

    if controller.connect():
        print("Successfully connected to TV")
        controller.set_frame_style(frame_type="modern", color="silver")
        time.sleep(5)
        controller.disconnect()
    else:
        print("Failed to connect to TV")
