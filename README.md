# Port Scanner

A web-based TCP Port Scanner built using **Python** and **Flask** that scans a target host to identify open TCP ports and common network services.

## 🚀 Live Demo

**https://port-scanner-pzlv.onrender.com**

## 📂 GitHub Repository

**https://github.com/Harshita202004/Port-Scanner**

---

## Features

- Scan TCP ports of a target host or IP address
- Scan a custom port range
- Scan only common ports for faster results
- Detect common network services
- Concurrent port scanning using ThreadPoolExecutor
- Input validation and hostname resolution
- Responsive and user-friendly interface
- Displays scan duration and results

---

## Tech Stack

- Python
- Flask
- HTML5
- CSS3
- JavaScript

---

## Project Structure

```text
Port-Scanner/
│── static/
│   └── style.css
│
│── templates/
│   └── index.html
│
│── app.py
│── requirements.txt
│── README.md
```

---

## Installation

### Clone the repository

```bash
git clone https://github.com/Harshita202004/Port-Scanner.git
```

### Navigate to the project

```bash
cd Port-Scanner
```

### Create a virtual environment

```bash
python -m venv venv
```

### Activate the virtual environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux/macOS**

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
python app.py
```

Open your browser and visit:

```
http://127.0.0.1:5050
```

---

## How It Works

1. Enter a hostname or IP address.
2. Select a port range or choose common ports.
3. Click **Scan**.
4. The Flask backend resolves the hostname to an IP address.
5. Multiple ports are scanned concurrently using **ThreadPoolExecutor**.
6. Open ports and associated services are displayed on the webpage.

---

## Future Enhancements

- Export scan results to CSV/PDF
- Scan history
- Dark mode
- Progress bar
- Advanced scanning options
- Service banner detection



