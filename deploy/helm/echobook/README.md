# EchoBook Helm chart

Installs the EchoBook server and web client. See `values.yaml` for every setting.

```sh
helm install echobook deploy/helm/echobook
```

- With the default SQLite database keep `server.replicas` at 1. For more replicas set
  `database.url` (or `database.existingSecret`) to PostgreSQL or MariaDB.
- Leave `ingress.className` and `server.persistence.storageClass` empty to use the cluster's
  defaults.

## DLNA (TVs, speakers and DLNA apps)

The server can act as a DLNA/UPnP media server for devices on your LAN. It is off by default, and
even when it is on, each repo's owner must also turn DLNA on for that repo. See the DLNA section of
the [server README](https://github.com/Sepiidae/echobook-server#dlna-tvs-speakers-and-dlna-apps).

```yaml
dlna:
  enabled: true
  hostNetwork: true        # the default; see below
  port: 8200               # TCP port of the DLNA server
  name: "EchoBook"         # what devices list; empty uses the server's default
  interfaces: []           # IPv4 addresses to serve on; empty: the default route's private address
```

**Why `hostNetwork`.** Devices find a DLNA server by SSDP, multicast on UDP 1900. Multicast doesn't
cross the pod network, and a Service or Ingress can't carry it, so the server pod runs on the
node's network. The chart then sets `dnsPolicy: ClusterFirstWithHostNet` so the pod still resolves
cluster services such as the database.

Trade-offs of `hostNetwork`:

- **Node ports.** The API port (`server.port`, 8080), the DLNA port (`dlna.port`) and UDP 1900 are
  bound on the node itself. They must be free there, and anything that can reach the node can reach
  them. Keep the node's firewall closed to the internet for these ports.
- **One pod per node.** Two pods can't bind the same ports on one node, so the chart switches the
  server to the `Recreate` strategy (a short outage on upgrade) and refuses `server.replicas` > 1
  with DLNA on.
- **The node must be on the LAN** your TVs are on. Devices see the DLNA server at the address of
  whichever node runs the pod; if the pod moves to another node, it announces itself from there.
  Pin it with your own scheduling if some nodes aren't on that network.
- **No authentication.** Anyone on the LAN who can reach the DLNA port can browse and play the
  shared repos. The server answers only private, link-local and loopback addresses, but don't
  forward the DLNA port or UDP 1900 to the internet.
- **Host network policies.** NetworkPolicies generally don't apply to host-network pods.

**Without `hostNetwork`** (`dlna.hostNetwork: false`) the pod stays on the pod network and SSDP
discovery won't reach your LAN. Use this only if you attach the pod to the LAN another way, such as
a Multus/macvlan secondary interface: put the network annotation in `dlna.podAnnotations` and its
address in `dlna.interfaces`.

The chart doesn't create a Service for the DLNA port: DLNA is for the local network only.
