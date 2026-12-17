# Virtual Machines & Containers

**Navi8torLab · Learn • Experiment • Automate · v4.0**

A concise, practical infrastructure guide for system administrators, DevOps and platform engineers. Examples assume Linux with Docker Engine and the Compose plugin; Docker Desktop on Windows/macOS runs Linux containers through a Linux VM.

## 1. What is a virtual machine?

A VM is a software-defined computer. A hypervisor provides virtual CPUs, memory, disks and network interfaces; each VM boots its own guest operating system and kernel, then runs applications.

- **Type 1:** runs directly on the physical host (e.g., VMware ESXi).
- **Type 2:** runs on a host operating system (e.g., VirtualBox).
- Manage VMs through templates, virtual disks, virtual switches, snapshots and backups. A snapshot is not a substitute for an independent backup.
- Use VMs for separate operating systems, legacy workloads and stronger kernel-level isolation.

![Virtual machines versus containers](diagrams/01-vm-vs-container.png)

## 2. What is a container?

A container is an isolated process (or group of processes) packaged with its application and user-space dependencies. Linux containers share the kernel of their Linux host. Namespaces isolate resources such as process IDs and networks; cgroups control resource usage. Containers do not boot a separate guest kernel.

| Feature | Virtual machine | Container |
|---|---|---|
| Virtualization | Virtual hardware | OS/process level |
| Kernel | Individual guest kernel | Shared host kernel |
| Footprint | Usually larger | Usually smaller |
| Startup | Typically seconds to minutes | Typically milliseconds to seconds (app dependent) |
| Isolation | Separate guest kernel | Shared kernel; namespaces and cgroups |
| OS flexibility | Different supported guest OSes | Compatible host kernel and CPU architecture |
| Portability | VM disk/template | OCI image + runtime configuration |
| Scaling | Provision another VM | Start another container |
| Storage | Virtual disk | Writable layer + volumes/bind mounts |

**They complement each other:** run Docker on a Linux VM on vSphere, or run Kubernetes nodes as VMs with a CRI runtime such as containerd. Kubernetes does not require Docker Engine.

![VM networking and containers on VMs](diagrams/02-vm-network.png)

A VM's vNIC connects to a virtual switch or port group. A bridged/external VM can have its own LAN IP; a NAT network instead may require host port forwarding. VLANs, routing and guest firewalls determine reachability. The VM's virtual disk can live on a datastore.

## 3. Docker fundamentals

Docker Engine is a platform for building and running containers. The Docker CLI sends commands to the Docker daemon; the daemon manages images, containers, networks and volumes and uses a runtime to launch processes.

- **Dockerfile:** recipe for building an image.
- **Image:** read-only layered application package (e.g., `nginx:alpine`).
- **Registry:** stores and distributes images (Docker Hub, Harbor or Nexus).
- **Container:** running or stopped instance of an image, with its own writable layer.
- **Volume:** Docker-managed persistent storage; survives container removal unless explicitly deleted.
- **Bind mount:** maps a specific host path into a container.

![Docker image lifecycle](diagrams/03-docker-lifecycle.png)

### Lab 1 — Run NGINX

Install Docker for your platform using the [official instructions](https://docs.docker.com/engine/install/). Verify:

~~~bash
docker version
docker compose version
~~~

Run a container and publish its web port to your local host:

~~~bash
docker run -d \
  --name web-demo \
  -p 127.0.0.1:8080:80 \
  nginx:alpine

docker ps
curl http://localhost:8080
docker logs web-demo
docker exec -it web-demo sh
# Type exit to leave the shell
docker stop web-demo
docker rm web-demo
~~~

### Lab 2 — Build your own image

See [Dockerfile lab](labs/dockerfile/README.md). It packages a simple static website inside an NGINX image.

### Dockerfiles and private registries

Read the [Dockerfile and container registry guide](docs/dockerfile-and-registries.md) for annotated instructions, build-time versus runtime behavior, parameterized base images, Nexus build/push/pull workflows, Compose, Kubernetes, internal CA trust and the Navi8torLab air-gap design.

![Annotated Dockerfile](diagrams/06-dockerfile-annotated.png)

![Navi8torLab registry architecture](diagrams/07-navi8torlab-registry.png)

## 4. Container networking and service exposure

Docker creates isolated networks. With a user-defined Linux bridge network, containers have private IPs and can resolve one another using container or Compose service names. Docker commonly uses masquerading/NAT for outbound Internet traffic and port-forwarding rules for published inbound ports.

![Docker bridge and published ports](diagrams/04-docker-network.png)

| Network driver | Typical use |
|---|---|
| bridge | Containers communicating on one Docker host |
| host | Shares Linux host network namespace; port publishing is ignored |
| none | No external networking; loopback only |
| overlay | Multi-host networking, commonly Docker Swarm |
| macvlan / ipvlan | Containers connected more directly to an external network; requires network design |

### How a service becomes reachable

| Configuration | Effect |
|---|---|
| `EXPOSE 80` in Dockerfile | Documents intended port; does not publish it |
| `-p 8080:80` | Host port 8080 → container port 80; binds all host interfaces by default |
| `-p 127.0.0.1:8080:80` | Publishes on host loopback only (current Docker Engine) |
| Compose `ports: ["8080:80"]` | Equivalent host-port mapping |
| Compose `expose: ["80"]` | Documents internal service port; does not publish on host |

The app must listen on a reachable container interface (usually `0.0.0.0`), not just its own loopback. Published ports can be reachable through the host IP if routing and firewall rules permit. Docker modifies firewall rules; verify exposure rather than relying on assumptions about the host firewall.

A reverse proxy (NGINX, Traefik or HAProxy) can publish HTTP/HTTPS on 80/443, route by hostname and terminate TLS. DNS points clients at the proxy/host. Keep database ports unpublished unless explicitly required. In Kubernetes, Services, Ingress and Gateway API provide different exposure mechanisms.

### Lab 3 — Test container-to-container communication

~~~bash
docker network create lab-net

docker run -d \
  --name net-web \
  --network lab-net \
  nginx:alpine

docker run --rm \
  --network lab-net \
  busybox:1.37 \
  wget -qO- http://net-web:80

docker network inspect lab-net
docker rm -f net-web
docker network rm lab-net
~~~

No host port is required for this internal request.

## 5. Docker Compose

Compose defines a multi-container application in one YAML file. It creates services, networks and volumes together using `docker compose up`. Services on the same network can discover each other by service name. It is useful for labs, development and single-host deployments; Kubernetes is a separate orchestrator for distributed workloads.

![Docker Compose web and API stack](diagrams/05-docker-compose.png)

The included [Compose lab](labs/compose/README.md) runs NGINX in front of a Python backend. Only NGINX is published; NGINX forwards `/api/` to the backend by service name. A named volume stores backend content.

~~~bash
cd labs/compose
docker compose config
docker compose up -d
docker compose ps
curl http://localhost:8080/
curl http://localhost:8080/api/
docker compose logs
docker compose down
~~~

`docker compose down` removes project containers and networks, but retains named volumes by default. `docker compose down -v` also deletes the project's named volumes: use only when the stored data is intentionally disposable.

## 6. Operations quick reference

| Task | VM | Docker |
|---|---|---|
| Provision | Clone a template | `docker run` / `docker compose up -d` |
| Inspect | Hypervisor console, guest logs | `docker inspect NAME` |
| View processes | Guest OS tools | `docker top NAME` |
| CPU / memory | Hypervisor metrics | `docker stats` |
| Troubleshoot networking | vNIC, vSwitch, VLAN, IP, firewall | `docker network inspect NET`, `docker port NAME` |
| Logs | Guest OS/application | `docker logs NAME` |
| Data protection | Guest/application-aware backup | Back up volumes and external databases separately |
| Patching | Patch guest OS and apps | Rebuild image, scan and replace container |

**Production basics:** use trusted images and immutable digest/version pinning, patch hosts and guests, apply resource limits, run as non-root where supported, restrict privileges, keep secrets outside images/Git, publish only necessary ports, back up persistent data and monitor logs/health. Docker daemon access is highly privileged. Example tags are convenient for a lab, not a production release policy.

## 7. Review questions

1. Why can a VM run a different guest kernel but a Linux container cannot?
2. What is the difference between a Docker image and container?
3. Does `EXPOSE 80` make a service accessible from your laptop?
4. What is the difference between `8080:80` and `127.0.0.1:8080:80`?
5. Why can Compose services reach one another using service names?
6. What happens to a named volume when the container is deleted?

**Answers:** 1) A VM virtualizes hardware; containers use the host kernel. 2) Image = package; container = instance. 3) No, publish a port or configure routing/proxy access. 4) All configured host interfaces by default versus loopback only. 5) Compose creates a network with Docker DNS. 6) It remains until explicitly removed.

## 8. Linux container internals

Explore the [Linux container internals chapter](docs/linux-container-internals.md) to understand namespace types, cgroup v2 resource limits, system calls, veth pairs, Linux bridges and a complete packet walk through the shared kernel.

![How containers communicate through the Linux kernel](diagrams/10-container-kernel-packet-flow.png)

Practice on a native Linux host using the [kernel networking inspection lab](labs/kernel-networking/README.md): inspect namespace IDs and cgroup files, trace TCP traffic with tcpdump, and verify that containers share a kernel.

## Repository contents

~~~text
vm-container-learning/
├── README.md
├── VERSION
├── diagrams/
│   ├── 01-vm-vs-container.png
│   ├── 02-vm-network.png
│   ├── 03-docker-lifecycle.png
│   ├── 04-docker-network.png
│   ├── 05-docker-compose.png
│   ├── 06-dockerfile-annotated.png
│   ├── 07-navi8torlab-registry.png
│   ├── 08-linux-namespace-isolation.png
│   ├── 09-linux-cgroups-resource-control.png
│   └── 10-container-kernel-packet-flow.png
├── docs/
│   ├── dockerfile-and-registries.md
│   └── linux-container-internals.md
├── labs/
│   ├── dockerfile/
│   ├── compose/
│   └── kernel-networking/
└── tools/
    ├── generate_diagrams.py
    └── generate_kernel_diagrams.py
~~~

## References

- [Docker: What is a container?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)
- [Docker: Network drivers](https://docs.docker.com/engine/network/drivers/)
- [Docker: Bridge networks](https://docs.docker.com/engine/network/drivers/bridge/)
- [Docker: Port publishing](https://docs.docker.com/engine/network/port-publishing/)
- [Docker: Compose quickstart](https://docs.docker.com/compose/gettingstarted/)
- [Docker: Volumes](https://docs.docker.com/engine/storage/volumes/)
- [Red Hat: Introduction to Linux containers](https://access.redhat.com/kb/1353593)
