from flask import Flask, render_template, jsonify
from scapy.all import ARP, Ether, srp
import netaddr
import socket
import subprocess
import platform
import json
import requests
from datetime import datetime
import threading
import time

app = Flask(__name__)

# Cache for MAC vendor lookups
vendor_cache = {}
scan_results = []
last_scan_time = None

def get_network_info():
    """Get the local network information"""
    try:
        # Get hostname
        hostname = socket.gethostname()
        
        # Get local IP address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        
        # Calculate network range (assuming /24 subnet)
        ip_parts = local_ip.split('.')
        network_base = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}"
        network_range = f"{network_base}.0/24"
        
        return {
            'hostname': hostname,
            'local_ip': local_ip,
            'network_range': network_range
        }
    except Exception as e:
        print(f"Error getting network info: {e}")
        return {
            'hostname': 'Unknown',
            'local_ip': 'Unknown',
            'network_range': '192.168.1.0/24'
        }

def get_mac_vendor(mac_address):
    """Look up MAC address vendor using MAC Vendors API"""
    # Remove separators and convert to uppercase
    mac_clean = mac_address.replace(':', '').replace('-', '').upper()
    
    # Check cache first
    if mac_clean in vendor_cache:
        return vendor_cache[mac_clean]
    
    try:
        # Use MAC Vendors API (free tier)
        # First 6 characters (OUI) are used for vendor lookup
        oui = mac_clean[:6]
        url = f"https://api.macvendors.com/{mac_address}"
        
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            vendor = response.text.strip()
            vendor_cache[mac_clean] = vendor
            return vendor
        else:
            vendor_cache[mac_clean] = "Unknown"
            return "Unknown"
    except Exception as e:
        print(f"Error looking up vendor for {mac_address}: {e}")
        vendor_cache[mac_clean] = "Unknown"
        return "Unknown"

def scan_network():
    """Scan the network for active devices using ARP"""
    global scan_results, last_scan_time
    
    network_info = get_network_info()
    network_range = network_info['network_range']
    
    print(f"Scanning network: {network_range}")
    
    clients = []
    
    try:
        # Create ARP request
        arp_request = ARP(pdst=network_range)
        broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
        arp_request_broadcast = broadcast / arp_request
        
        # Send ARP request and receive responses
        # Increase timeout for slower networks
        answered_list = srp(arp_request_broadcast, timeout=3, verbose=False, retry=2)[0]
        
        for element in answered_list:
            client_info = {
                'ip': element[1].psrc,
                'mac': element[1].hwsrc,
                'vendor': get_mac_vendor(element[1].hwsrc),
                'hostname': get_hostname(element[1].psrc),
                'status': 'Online',
                'last_seen': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            clients.append(client_info)
        
        # Sort by IP address
        try:
            clients.sort(key=lambda x: netaddr.IPAddress(x['ip']))
        except:
            # Fallback: sort as strings if netaddr fails
            clients.sort(key=lambda x: x['ip'])
        
        scan_results = clients
        last_scan_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        print(f"Found {len(clients)} devices")
        return clients
        
    except PermissionError:
        error_msg = "Permission denied. Please run with administrator/root privileges."
        print(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Error during network scan: {e}"
        print(error_msg)
        raise Exception(error_msg)

def get_hostname(ip):
    """Try to get hostname from IP address"""
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except:
        return "Unknown"

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/scan', methods=['POST'])
def scan():
    """API endpoint to trigger network scan"""
    try:
        clients = scan_network()
        return jsonify({
            'success': True,
            'clients': clients,
            'scan_time': last_scan_time,
            'count': len(clients)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/clients', methods=['GET'])
def get_clients():
    """API endpoint to get current scan results"""
    network_info = get_network_info()
    return jsonify({
        'success': True,
        'clients': scan_results,
        'scan_time': last_scan_time,
        'network_info': network_info,
        'count': len(scan_results)
    })

@app.route('/api/network-info', methods=['GET'])
def network_info():
    """API endpoint to get network information"""
    return jsonify({
        'success': True,
        'network_info': get_network_info()
    })

if __name__ == '__main__':
    print("Starting Network Client Monitor...")
    print("Dashboard will be available at http://localhost:5000")
    print("Press Ctrl+C to stop")
    
    # Perform initial scan
    scan_network()
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)

