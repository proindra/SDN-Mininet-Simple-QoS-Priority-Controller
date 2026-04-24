#!/usr/bin/python3

from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
import subprocess

def run_qos_topology():
    # 1. Initialize Mininet with a Remote Controller (POX)
    net = Mininet(controller=RemoteController, switch=OVSKernelSwitch)

    info('*** Adding POX Controller\n')
    c0 = net.addController('c0', controller=RemoteController, ip='127.0.0.1', port=6633)

    info('*** Adding Hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='10.0.0.2', mac='00:00:00:00:00:02')

    info('*** Adding Switch\n')
    s1 = net.addSwitch('s1')

    info('*** Creating Links\n')
    # Link host 1 to switch 1 (creates interface s1-eth1)
    net.addLink(h1, s1)
    # Link host 2 to switch 1 (creates interface s1-eth2)
    net.addLink(h2, s1)

    info('*** Starting Network\n')
    net.build()
    c0.start()
    s1.start([c0])

    info('*** Configuring Hardware QoS Queues via OVS-VSCTL\n')
    # Apply the QoS queues to s1-eth2 (the egress port sending traffic to h2).
    # - Queue 0: Default (10 Mbps)
    # - Queue 1: High Priority / Real-Time (8-10 Mbps)
    # - Queue 2: Low Priority / Throttled (Capped at 2 Mbps)
    
    qos_cmd = (
        "ovs-vsctl set port s1-eth2 qos=@newqos -- "
        "--id=@newqos create qos type=linux-htb other-config:max-rate=10000000 queues=0=@q0,1=@q1,2=@q2 -- "
        "--id=@q0 create queue other-config:min-rate=10000000 other-config:max-rate=10000000 -- "
        "--id=@q1 create queue other-config:min-rate=8000000 other-config:max-rate=10000000 -- "
        "--id=@q2 create queue other-config:max-rate=2000000"
    )
    
    subprocess.call(qos_cmd, shell=True)
    info('*** QoS Queues Initialized Successfully.\n')
    
    info('*** Starting Mininet CLI\n')
    CLI(net)

    info('*** Stopping Network and Cleaning Up\n')
    net.stop()
    # Clear out the QoS rules on exit so they don't persist in the OVS database
    subprocess.call("ovs-vsctl clear Port s1-eth2 qos", shell=True)
    subprocess.call("ovs-vsctl --all destroy qos", shell=True)
    subprocess.call("ovs-vsctl --all destroy queue", shell=True)

if __name__ == '__main__':
    setLogLevel('info')
    run_qos_topology()
