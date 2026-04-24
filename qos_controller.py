from pox.core import core
import pox.openflow.libopenflow_01 as of
from pox.lib.packet.ipv4 import ipv4

log = core.getLogger()

class QoSController (object):
    def __init__ (self, connection):
        self.connection = connection
        connection.addListeners(self)

    def _handle_PacketIn (self, event):
        packet = event.parsed

        # 1. Handle ARP packets so hosts can discover each other's MAC addresses
        if packet.type == packet.ARP_TYPE:
            msg = of.ofp_packet_out()
            msg.data = event.ofp
            msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
            self.connection.send(msg)
            return

        # 2. Handle IP traffic and apply QoS Queues
        if packet.type == packet.IP_TYPE:
            ip_packet = packet.payload
            
            msg = of.ofp_flow_mod()
            msg.match = of.ofp_match.from_packet(packet)
            msg.idle_timeout = 10
            msg.hard_timeout = 30

            # Determine physical output port (h1 is port 1, h2 is port 2)
            out_port = 2 if str(ip_packet.dstip) == "10.0.0.2" else 1

            # High Priority: Pings (ICMP) and Real-time (UDP) -> Queue 1
            if ip_packet.protocol == ipv4.ICMP_PROTOCOL or ip_packet.protocol == ipv4.UDP_PROTOCOL:
                log.info(f"High Priority Traffic to Port {out_port} -> Queue 1")
                msg.actions.append(of.ofp_action_enqueue(port=out_port, queue_id=1))
            
            # Low Priority: Bulk Data (TCP/Other) -> Queue 2
            else:
                log.info(f"Low Priority Traffic to Port {out_port} -> Queue 2")
                msg.actions.append(of.ofp_action_enqueue(port=out_port, queue_id=2))

            self.connection.send(msg)

def launch ():
    def start_switch (event):
        log.debug("Controlling %s" % (event.connection,))
        QoSController(event.connection)
    core.openflow.addListenerByName("ConnectionUp", start_switch)
