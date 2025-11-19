# network-client-monitor
A lightweight Flask-based network scanning tool that detects active devices on a local network using ARP requests. Displays IP, MAC, hostname, and vendor information through a clean, modern web dashboard. Includes real-time scan results, vendor lookup, and automatic device sorting. Designed for learning, monitoring, and basic network analysis.
A Python-based network scanning tool with a beautiful web dashboard that discovers devices on your local network, identifies their MAC addresses, looks up vendor information, and displays everything in a modern, real-time interface.

## Features

- 🔍 **Network Scanning**: Automatically scans your local network for active devices
- 📱 **MAC Address Detection**: Captures MAC addresses of all discovered devices
- 🏢 **Vendor Lookup**: Identifies device manufacturers using MAC address vendor database
- 🌐 **Web Dashboard**: Beautiful, responsive web interface to view all network clients
- 📊 **Real-time Stats**: Shows total devices, online devices, and unique vendors
- 🔄 **Auto-refresh**: Automatically updates the device list every 30 seconds
- 💻 **Hostname Resolution**: Attempts to resolve hostnames for discovered devices

## Requirements

- Python 3.7 or higher
- Administrator/root privileges (required for network scanning)
- Windows, Linux, or macOS

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   **Note for Windows users:** You may need to install additional dependencies for `scapy`:
   ```bash
   pip install scapy
   ```
   
   If you encounter issues with `scapy` on Windows, you may need to install Npcap (WinPcap successor):
   - Download from: https://npcap.com/

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Open your web browser and navigate to:**
   ```
   http://localhost:5000
   ```

## Usage

1. **Start the application** (requires administrator privileges on Windows):
   - Windows: Right-click PowerShell/Command Prompt and select "Run as Administrator", then run `python app.py`
   - Linux/Mac: Run with `sudo python app.py`

2. **Access the dashboard** at `http://localhost:5000`

3. **Click "Scan Network"** to discover devices on your network

4. **View the results** in the table showing:
   - IP Address
   - MAC Address
   - Vendor/Manufacturer
   - Hostname
   - Status
   - Last Seen timestamp

5. **Use "Refresh"** to reload the current scan results without re-scanning

## How It Works

- **Network Discovery**: Uses ARP (Address Resolution Protocol) to discover active devices on your local network
- **MAC Vendor Lookup**: Queries the MAC Vendors API (https://api.macvendors.com) to identify device manufacturers
- **Web Interface**: Flask-based REST API serves data to a modern, responsive web dashboard

## API Endpoints

- `GET /` - Main dashboard page
- `POST /api/scan` - Trigger a new network scan
- `GET /api/clients` - Get current scan results
- `GET /api/network-info` - Get network information

## Troubleshooting

### Permission Errors
- **Windows**: Run PowerShell/CMD as Administrator
- **Linux/Mac**: Use `sudo` to run the script

### No Devices Found
- Ensure you're on the correct network
- Check that your firewall isn't blocking ARP requests
- Try running with administrator/root privileges

### Scapy Installation Issues
- On Windows, install Npcap: https://npcap.com/
- On Linux, you may need: `sudo apt-get install python3-scapy` or `sudo yum install python3-scapy`
- On Mac: `brew install scapy` or use pip

### MAC Vendor Lookup Fails
- The application uses a free API that may have rate limits
- Vendor information is cached to reduce API calls
- Some MAC addresses may not be in the database and will show as "Unknown"

## Security Note

This tool scans your local network. Only use it on networks you own or have permission to scan. Network scanning may be restricted by your organization's policies.

## License

This project is provided as-is for educational and personal use.


