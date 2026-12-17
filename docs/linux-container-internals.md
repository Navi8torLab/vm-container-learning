# Linux Container Internals: Namespaces, cgroups and Kernel Networking

**Navi8torLab · Learn • Experiment • Automate**

[Return to main guide](../README.md) · [Hands-on kernel networking lab](../labs/kernel-networking/README.md)

## 1. One Linux kernel, many containers

On a native Linux container host, the kernel manages CPU scheduling, memory, processes, networking, filesystems and device drivers. An application enters the kernel through system calls such as `openat()`, `read()`, `write()`, `socket()`, `connect()`, `send()` and `recv()`. Each container image contains the application, user-space libraries and files, not a separate booted kernel. Different Linux distributions can run as containers on a compatible host kernel.

| Mechanism | Responsibility |
|---|---|
| Namespaces | Isolate a process's view of system resources |
| cgroups | Account for and control resource consumption |
| Kernel | Execute system calls and enforce policies |
| Runtime (e.g. containerd/runc) | Configure isolation and launch container processes |

Linux containers in Docker Desktop on macOS/Windows ordinarily share the Linux VM's kernel, not the desktop OS kernel. Unlike a VM, a native Linux container does not boot a separate guest OS kernel. Namespaces and cgroups alone are not complete security boundaries; capabilities, filesystem access, seccomp, SELinux/AppArmor and permissions matter too.

## 2. Namespaces: resource isolation

![Linux namespace architecture](../diagrams/08-linux-namespace-isolation.png)

A namespace groups processes that share a particular resource view. The kernel maintains the namespace objects; multiple processes can be members of one namespace. The runtime selects or creates namespace membership when launching containers.

| Namespace | What it isolates |
|---|---|
| PID | Process IDs and visibility |
| NET | Network devices, addresses, routes, sockets, network firewall state |
| MNT | Filesystem mount points |
| UTS | Hostname and NIS domain name |
| IPC | System V IPC and POSIX message queue resources |
| USER | User/group IDs and namespace-scoped capabilities |
| CGROUP | View of the cgroup hierarchy (not the resource controller itself) |
| TIME | Offsets for certain system clocks |

Containers can intentionally share namespaces; not all namespace types are necessarily isolated by default. UID 0 in a container is not automatically mapped to an unprivileged host UID unless user namespace remapping or rootless configuration supplies that mapping.

### PID namespace

| View | NGINX | Python |
|---|---:|---:|
| Host PID | 2417 | 2568 |
| Container-local PID | 1 | 1 |

The host can see both processes under its PID namespace. The containers normally see only their own PID namespace and descendants. Example PIDs are illustrative. PID 1 in a container is special for signal handling and child reaping.

~~~bash
docker top api
docker inspect --format '{{.State.Pid}}' api
~~~

### Network namespace

| Resource | Client | API |
|---|---|---|
| Interface | eth0 | eth0 |
| IP | 172.20.0.2 | 172.20.0.3 |
| Default gateway | 172.20.0.1 | 172.20.0.1 |
| Loopback | 127.0.0.1 | 127.0.0.1 |

Two containers can bind the same TCP port on their own addresses because they have separate network namespaces. Publishing the same host port on the same host address can still conflict. Each container's localhost normally refers only to itself.

### Mount namespace

Containers can have different root filesystem content while using the same kernel. Mount namespaces isolate mount tables; an image filesystem plus a container writable layer provides the container's root filesystem. Bind mounts or named volumes can deliberately expose shared or persistent files.

## 3. cgroups: control groups

![Linux cgroup v2 architecture](../diagrams/09-linux-cgroups-resource-control.png)

Cgroups group tasks into a hierarchy so the kernel can account for and constrain their use of resources. Parent cgroup limits can constrain descendants. Modern Linux deployments commonly use cgroup v2.

| Controller | Purpose |
|---|---|
| cpu | CPU bandwidth and scheduling weight |
| cpuset | CPU and memory-node placement |
| memory | Memory accounting and limits |
| io | Block I/O bandwidth and operations |
| pids | Limit tasks (including threads) |
| hugetlb | Huge page consumption |

Example limits:

~~~bash
docker run -d \
  --name limited-web \
  --cpus="1.0" \
  --memory="512m" \
  --pids-limit=128 \
  nginx:alpine
~~~

CPU quota limits bandwidth, not dedicated cores. If a task group reaches its CPU quota, it can be throttled until the next period. The kernel attempts memory reclaim when a hard limit is reached; if insufficient memory can be reclaimed, cgroup OOM handling can kill processes. A PID limit can cause new process/thread creation to fail.

| cgroup v2 file | Example / meaning |
|---|---|
| cpu.max | 50000 100000 means 0.5 CPU of bandwidth (microseconds quota and period) |
| cpu.stat | CPU usage and throttling |
| memory.max | 268435456 bytes = 256 MiB |
| memory.current | Current memory use |
| memory.events | Memory limit and OOM events |
| pids.max | 64 tasks |
| pids.current | Current task count |
| io.stat | I/O accounting |

These limits are not reservations or guaranteed dedicated hardware. Docker resource flags map to kernel controls. Swap and parent cgroup policies may also affect behavior.

## 4. How two containers communicate through the shared kernel

![Container-to-container packet flow through the Linux kernel](../diagrams/10-container-kernel-packet-flow.png)

Assume rootful Docker Engine on a Linux host, both containers attached to the same user-defined bridge network.

| Component | Role |
|---|---|
| Application | Sends or receives data |
| System calls | Enter kernel socket operations |
| Network namespace | Holds interfaces, addresses, routes and sockets |
| TCP/IP stack | Implements transport and network protocols |
| eth0 | Container-side virtual Ethernet interface |
| veth pair | Connected virtual interfaces linking two namespaces |
| Linux bridge | Software Layer 2 switch in host network namespace |
| Docker DNS | Resolves service/container names on user-defined networks |

A veth pair is like a virtual Ethernet cable. One end is inside the container namespace (typically eth0); its host-side peer attaches to the bridge. A frame sent through one end appears at the other. Both interfaces and the bridge exist in the same Linux kernel.

### Packet walk

1. The client requests http://api:8080/. Docker DNS resolves api to 172.20.0.3 on the user-defined network.
2. The client opens a socket and initiates TCP using kernel system calls. Its network namespace routing table identifies the on-link destination; ARP resolves the destination MAC address if necessary.
3. The TCP handshake and subsequent HTTP data leave client eth0 (172.20.0.2), through its veth pair to the host-side veth.
4. The Linux bridge learns source MACs and forwards frames toward the API container's host-side veth peer.
5. The frame reaches the API's eth0 (172.20.0.3). Its TCP/IP stack finds the listening TCP socket on port 8080.
6. The kernel delivers data to the server application. The response travels back along the reverse path.

For this ordinary same-host, same-bridge flow, no physical NIC, NAT or published host port is required. Firewall/bridge policies can still affect connectivity. Traffic to another host or the internet follows the relevant routing and NAT configuration instead. Host networking, rootless networking and other drivers can have different paths.

## 5. Kubernetes connection (Navi8torLab)

| Capability | Docker Engine | Kubernetes |
|---|---|---|
| Process isolation | PID namespace per container by default | Typically per-container PID namespace unless Pod process sharing is enabled |
| Network isolation | Usually per-container network namespace | Containers within a Pod share the Pod network namespace |
| Runtime | Docker Engine uses containerd and a low-level runtime | containerd or CRI-O via CRI |
| Network setup | Docker networking | CNI plugin such as Flannel |
| CPU/memory | Docker flags | Container requests and limits |
| Enforcement | Kernel cgroups | Kernel cgroups |
| Discovery | Docker DNS on user-defined networks | CoreDNS and Kubernetes Services |

Containers within one Pod share an IP and can communicate using localhost. Distinct Pods normally have distinct IPs; their packet path depends on the CNI, node placement and network policy. CPU requests inform scheduling and relative resource allocation; CPU limits can throttle. Memory requests inform scheduling, while memory limits can lead to OOM kills. Kubernetes Services provide stable access to changing Pod endpoints.

## 6. Hands-on inspection

Run the [kernel networking lab](../labs/kernel-networking/README.md) to inspect Docker network bridges, veths, namespace references, cgroup controls, TCP traffic and shared kernel versions on a native Linux host.

## 7. Review questions

1. Can two containers both have PID 1? Why?
2. Can they both bind port 8080?
3. Does a cgroup limit reserve a physical CPU core?
4. What joins the container network namespace to a host bridge?
5. Does same-bridge traffic need a host port mapping?
6. How do containers in one Kubernetes Pod communicate?

**Answers:** 1) Yes, separate PID namespaces. 2) Yes, when their network namespaces are separate. 3) No, CPU quota is a bandwidth ceiling. 4) A veth pair. 5) No. 6) They share the Pod network namespace and can use localhost.

## References

- [Linux namespaces](https://man7.org/linux/man-pages/man7/namespaces.7.html)
- [Network namespaces](https://man7.org/linux/man-pages/man7/network_namespaces.7.html)
- [Virtual Ethernet devices](https://man7.org/linux/man-pages/man4/veth.4.html)
- [Linux kernel cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [Docker resource constraints](https://docs.docker.com/engine/containers/resource_constraints/)
- [Docker bridge networks](https://docs.docker.com/engine/network/drivers/bridge/)
