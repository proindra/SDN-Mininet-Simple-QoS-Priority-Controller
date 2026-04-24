# SDN QoS Priority Controller with Mininet and POX

Repo link : https://github.com/proindra/SDN-Mininet-Simple-QoS-Priority-Controller

This repository contains a Software-Defined Networking (SDN) project that implements a Quality of Service (QoS) controller. It demonstrates how to prioritize real-time, high-priority network traffic (like ICMP pings or UDP streams) over heavy, low-priority bulk data transfers (like TCP file transfers) using Open vSwitch and the POX controller.

## 📌 Project Overview

In a standard network without QoS, a massive file transfer can consume all available bandwidth on a switch link, causing massive latency spikes or dropped packets for other critical traffic. 

This project solves that by utilizing an SDN approach:
1. **Data Plane:** Configures hardware-level Linux Hierarchical Token Bucket (HTB) queues on an Open vSwitch (OVS).
2. **Control Plane:** Uses a custom POX controller to intercept packets, identify the traffic type, and dynamically install OpenFlow rules to route the traffic into the appropriate priority queue.

### Key Features
* **Traffic Identification:** Distinguishes between ICMP/UDP (High Priority) and TCP (Low Priority).
* **Hardware Queueing:** Maps traffic to specific physical queues (Queue 1 for VIP traffic, Queue 2 throttled at 2 Mbps).
* **Automated Topology:** Uses a custom Python Mininet script to automate the network creation and OVS queue configuration.

## 🛠️ Technologies Used
* **Emulator:** [Mininet](http://mininet.org/)
* **SDN Controller:** [POX](https://github.com/noxrepo/pox)
* **Virtual Switch:** Open vSwitch (OVS)
* **Languages:** Python 3
* **Testing Tools:** `iperf`, `ping`

## 📁 Repository Structure

```text
SDN-Mininet-Simple-QoS-Priority-Controller/
├── qos_topo.py               # Mininet topology and OVS hardware queue setup script
├── pox/                      
│   └── ext/                  
│       └── qos_controller.py # The custom POX SDN routing and classification logic
└── README.md                 # Project documentation
```
*(Note: The full POX controller source code must be downloaded separately. Place `qos_controller.py` into the `pox/ext/` directory before running).*

## 🚀 Installation and Setup

### 1. Prerequisites
Ensure you have Mininet and Open vSwitch installed on your Linux environment (Ubuntu recommended).
```bash
sudo apt update
sudo apt install mininet openvswitch-switch -y
```

### 2. Install POX Controller
Clone the official POX repository into your workspace:
```bash
git clone [https://github.com/noxrepo/pox.git](https://github.com/noxrepo/pox.git)
```

### 3. File Placement
Place the files from this repository into the correct directories:
* Move `qos_controller.py` into the POX extensions folder: `pox/ext/qos_controller.py`
* Keep `qos_topo.py` in your main working directory.

## 💻 How to Run the Simulation

You will need two separate terminal windows.

### Terminal 1: Start the POX Controller
Navigate to your downloaded `pox` directory and start the controller logic:
```bash
cd pox
./pox.py log.level --DEBUG qos_controller
```

### Terminal 2: Start the Mininet Topology
Run the custom Mininet script to build the network and configure the OVS queues:
```bash
sudo python3 qos_topo.py
```

## 📊 Testing and Evaluation

Once the `mininet>` CLI prompt appears in Terminal 2, run the following commands to prove the QoS rules are working.

**1. Start a background TCP server on Host 2:**
```text
mininet> h2 iperf -s &
```

**2. Saturate the network link from Host 1:**
*(This blasts a heavy TCP transfer, clogging the default queues)*
```text
mininet> h1 iperf -c 10.0.0.2 -t 60 &
```

**3. Measure Latency Impact (High Priority):**
*(While the transfer is running, send pings)*
```text
mininet> h1 ping -c 15 10.0.0.2
```
![Terminal Screenshot]](Screenshots/S1.jpeg)

### Expected Results
Despite the 10 Mbps link being completely saturated by the `iperf` TCP transfer, the ICMP pings will succeed with an exceptionally low latency (e.g., ~0.075 ms). 

This proves that the POX controller successfully intercepted the high-priority pings and routed them into **Queue 1**, completely bypassing the congested traffic jam in the lower-priority queues. *(Note: Initial packet loss of 1-2 packets is expected behavior as the controller resolves ARP and installs the initial OpenFlow rules).*