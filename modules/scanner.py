# modules/scanner.py
import nmap
from typing import List, Dict

def scan_host(target: str, ports: str = "1-1024") -> List[Dict]:
    """
    Scans a target IP/hostname for ports and returns list of dicts:
    [{'port': 22, 'protocol': 'tcp', 'state': 'open', 'service': 'ssh'}, ...]
    """
    scanner = nmap.PortScanner()
    try:
        scanner.scan(hosts=target, ports=ports, arguments='-sV')  # service version detection
    except Exception as e:
        return [{"error": f"nmap scan failed: {e}"}]

    results = []
    for host in scanner.all_hosts():
        if 'tcp' in scanner[host]:
            for port, portdata in scanner[host]['tcp'].items():
                results.append({
                    "host": host,
                    "port": port,
                    "protocol": "tcp",
                    "state": portdata.get("state"),
                    "service": portdata.get("name"),
                    "product": portdata.get("product"),
                })
        # handle udp if needed
    return results

def quick_host_summary(results: List[Dict]) -> Dict:
    total = len(results)
    open_ports = sum(1 for r in results if r.get("state") == "open")
    risky = [r for r in results if r.get("service") in ("ftp", "telnet", "smb", "http") and r.get("state") == "open"]
    return {
        "total_ports": total,
        "open_ports": open_ports,
        "risky_services_count": len(risky),
        "risky_services": risky
    }

# Example usage:
# print(scan_host("127.0.0.1"))
