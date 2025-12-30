# Samsung TV Screensaver with Silver Decorative Frame

Automatically discover your Samsung TV on the network and configure a screensaver with a beautiful silver decorative frame.

## Features

- 🔍 Automatic Samsung TV discovery on your local network
- 🎨 Art Mode activation (for compatible Samsung TVs, especially The Frame series)
- 🖼️ Silver decorative frame configuration
- 🔌 WebSocket API support for modern Samsung TVs (2016+)

## Requirements

- Python 3.6+
- Samsung Smart TV (2016 or newer recommended)
- TV and computer on the same network
- Network discovery enabled on TV

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Automatic Discovery

Run the main script to automatically discover and configure your TV:

```bash
python main.py
```

The script will:
1. Scan your network for Samsung TVs
2. Let you select your TV if multiple are found
3. Connect to the TV (you'll need to approve the connection on the TV)
4. Configure the screensaver with a silver decorative frame

### Manual IP Address

If automatic discovery doesn't work, you can specify your TV's IP address:

```bash
python main.py 192.168.1.100
```

## How It Works

### Network Discovery

The application uses two methods to find your Samsung TV:

1. **SSDP/UPnP Discovery**: Broadcasts a discovery request to find Samsung devices
2. **Port Scanning**: Scans common Samsung TV ports (8001, 8002) as a fallback

### TV Control

Once discovered, the application:
- Connects via WebSocket (port 8001 or 8002)
- Sends commands to enable Art Mode
- Configures the frame style to use a silver decorative frame

## Supported TVs

This application works best with:
- **Samsung The Frame** (2017-2024 models)
- **Samsung QLED** TVs with Art Mode
- Other Samsung Smart TVs (2016+) with limited functionality

## Troubleshooting

### TV Not Found

1. Ensure your TV is powered on
2. Verify the TV is connected to the same network as your computer
3. Check that network discovery is enabled on the TV
4. Try disabling your firewall temporarily
5. Use manual IP address mode

### Connection Refused

1. When you run the script, a prompt should appear on your TV
2. Select "Allow" or "Accept" on the TV screen
3. The TV may remember this permission for future connections

### Art Mode Not Available

Art Mode is primarily available on:
- Samsung The Frame TVs
- Some Samsung QLED models

For other TVs, the script will still attempt to activate a screensaver mode, but frame customization may be limited.

## Advanced Usage

### Module Usage

You can also use the modules independently in your own scripts:

```python
from samsung_tv_discovery import SamsungTVDiscovery
from samsung_tv_controller import SamsungTVController

# Discover TVs
discovery = SamsungTVDiscovery()
devices = discovery.discover(timeout=5)

# Connect to a TV
controller = SamsungTVController(devices[0]['ip'])
controller.connect()

# Set frame style
controller.set_frame_style(frame_type="modern", color="silver")

# Disconnect
controller.disconnect()
```

## Files

- `main.py` - Main application script
- `samsung_tv_discovery.py` - TV discovery module
- `samsung_tv_controller.py` - TV control module
- `requirements.txt` - Python dependencies

## Notes

- The first connection requires user approval on the TV
- Some features may vary depending on your TV model and firmware version
- For The Frame TVs, additional customization is available via the SmartThings app

## License

This project is provided as-is for personal use.
