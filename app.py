from flask import Flask, render_template, request, jsonify
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

app = Flask(__name__)

# Common ports preset (you can modify/add as needed)
COMMON_PORTS = [
    20, 21, 22, 23, 25, 53, 67, 68, 69, 80, 110, 123, 137, 138, 139, 143,
    161, 162, 389, 443, 445, 465, 514, 587, 636, 993, 995, 1433, 1521,
    2049, 3306, 3389, 5432, 5900, 8080
]

# Optional: map ports to common service names
PORT_NAMES = {
    20: "FTP Data", 21: "FTP Control", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 67: "DHCP", 68: "DHCP", 69: "TFTP", 80: "HTTP", 110: "POP3",
    123: "NTP", 137: "NetBIOS", 138: "NetBIOS", 139: "NetBIOS", 143: "IMAP",
    161: "SNMP", 162: "SNMP", 389: "LDAP", 443: "HTTPS", 445: "SMB",
    465: "SMTPS", 514: "Syslog", 587: "SMTP", 636: "LDAPS", 993: "IMAPS",
    995: "POP3S", 1433: "MSSQL", 1521: "Oracle", 2049: "NFS", 3306: "MySQL",
    3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 8080: "HTTP-Alt"
}

def scan_port_simple(ip, port, timeout=0.6):
    """
    Attempt to connect to a given ip:port.
    Returns True if open, False otherwise.
    Uses connect_ex which returns 0 on success.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        result = s.connect_ex((ip, port))
        s.close()
        return result == 0
    except Exception:
        return False

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/scan", methods=["POST"])
def api_scan():
    data = request.get_json() or {}
    host = (data.get("host") or "").strip()
    use_common = bool(data.get("use_common"))

    # Parse start/end ports with safe fallback
    try:
        start = int(data.get("start_port", 1))
    except (ValueError, TypeError):
        start = 1
    try:
        end = int(data.get("end_port", 1024))
    except (ValueError, TypeError):
        end = 1024

    if not host:
        return jsonify({"error": "Host is required"}), 400

    # Clamp ports to valid range
    start = max(1, start)
    end = min(65535, end)
    if end < start:
        return jsonify({"error": "End port must be >= start port"}), 400
    requested_range_size = end - start + 1
    if requested_range_size > 20000:
        # Prevent excessively large scans from clients by default
        return jsonify({"error": "Requested port range too large"}), 400

    # Resolve host to IP (with error handling)
    try:
        ip = socket.gethostbyname(host)
    except socket.gaierror:
        return jsonify({"error": "Could not resolve host"}), 400

    # Prepare ports to scan
    if use_common:
        # Keep only common ports within the requested range; if none match, fallback to full COMMON_PORTS
        ports = [p for p in COMMON_PORTS if start <= p <= end]
        if not ports:
            ports = [p for p in COMMON_PORTS if 1 <= p <= 65535]
    else:
        ports = list(range(start, end + 1))

    # Scan ports concurrently
    open_ports = []
    start_time = time.time()

    # Choose a reasonable max_workers: not more than 500 and not more than number of ports
    max_workers = min(200, max(4, len(ports)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_port = {executor.submit(scan_port_simple, ip, p): p for p in ports}
        for future in as_completed(future_to_port):
            port = future_to_port[future]
            try:
                is_open = future.result()
            except Exception:
                is_open = False
            if is_open:
                open_ports.append(port)

    open_ports.sort()
    duration = time.time() - start_time

    # Build two variations in the response:
    # 1) open_ports_simple: list of integers (front-end-friendly for "Port " + port)
    # 2) open_ports_info: list of objects with port and service fields
    open_ports_info = [{"port": p, "service": PORT_NAMES.get(p, "")} for p in open_ports]

    response = {
        "host": host,
        "ip": ip,
        "scanned_count": len(ports),
        "duration_seconds": round(duration, 3),
        "open_ports_simple": open_ports,       # e.g. [22, 80]
        "open_ports_info": open_ports_info    # e.g. [{"port":22,"service":"SSH"}, ...]
    }

    return jsonify(response), 200

if __name__ == "__main__":
    # By default Flask uses port 5000; set debug=False for production
    app.run(debug=True, host="127.0.0.1", port=5050)
