# Lab — Inspect namespaces, cgroups and the kernel packet path

[Container internals chapter](../../docs/linux-container-internals.md)

**Prerequisites:** native rootful Docker Engine on Linux (e.g., Ubuntu or RHEL), cgroup v2 for the controller file examples, host tools iproute2/util-linux and optionally tcpdump. Use a non-production lab host. Docker access is privileged. If air-gapped, use pre-staged local images or substitute approved Nexus image references.

Choose a subnet that does not overlap with the existing host, VPN or Docker networks. Ensure names `kernel-lab-net`, `br-navi-lab`, `kernel-client`, and `kernel-api` are unused; do not delete unrelated containers/networks.

## 1. Create the bridge network

~~~bash
docker network create \
  --driver bridge \
  --subnet 172.20.0.0/16 \
  --opt com.docker.network.bridge.name=br-navi-lab \
  kernel-lab-net
~~~

## 2. Launch client and API

~~~bash
docker run -d \
  --name kernel-client \
  --network kernel-lab-net \
  --ip 172.20.0.2 \
  --cpus="0.5" \
  --memory="256m" \
  --pids-limit=64 \
  busybox:1.37 \
  sleep 3600

docker run -d \
  --name kernel-api \
  --network kernel-lab-net \
  --network-alias api \
  --ip 172.20.0.3 \
  --cpus="1.0" \
  --memory="512m" \
  --pids-limit=128 \
  python:3.13-alpine \
  python -m http.server 8080 --bind 0.0.0.0
~~~

The network alias matches the architecture diagram. No host port is published. The Python HTTP server is for learning only.

## 3. Test internal communication

~~~bash
docker exec kernel-client ping -c 3 api
docker exec kernel-client wget -qO- http://api:8080/
~~~

Expected: HTML directory listing (retry if the server is still starting). Docker DNS resolves api on the network. Ping can depend on ICMP permissions, so the HTTP request is the primary application test.

## 4. Inspect topology

~~~bash
docker network inspect kernel-lab-net
ip addr show br-navi-lab
ip link show master br-navi-lab

docker exec kernel-client ip addr
docker exec kernel-client ip route
docker top kernel-client
docker top kernel-api
~~~

Host veth names are dynamically generated. Inspect bridge ports with `bridge link show` and learned addresses with `bridge fdb show br br-navi-lab`.

## 5. Inspect namespaces and kernel release

~~~bash
sudo lsns

API_PID=$(docker inspect --format '{{.State.Pid}}' kernel-api)
CLIENT_PID=$(docker inspect --format '{{.State.Pid}}' kernel-client)

sudo ls -l "/proc/$API_PID/ns"
sudo ls -l "/proc/$CLIENT_PID/ns"

sudo nsenter -t "$API_PID" -n ip addr
sudo nsenter -t "$API_PID" -n ip route
sudo nsenter -t "$API_PID" -n ss -lnt

uname -r
docker exec kernel-client uname -r
docker exec kernel-api uname -r
~~~

Expect distinct net/PID namespace references under default Docker settings and the same kernel release on native Linux. nsenter uses host tools in the selected network namespace. Do not use it to modify networking in a running production container.

## 6. Inspect cgroups

~~~bash
docker info --format '{{.CgroupVersion}}'
sudo cat "/proc/$API_PID/cgroup"
~~~

For cgroup v2 on a standard unified mount:

~~~bash
CGROUP_PATH=$(sudo awk -F: '$1 == "0" {print $3}' "/proc/$API_PID/cgroup")

sudo cat "/sys/fs/cgroup${CGROUP_PATH}/cpu.max"
sudo cat "/sys/fs/cgroup${CGROUP_PATH}/memory.max"
sudo cat "/sys/fs/cgroup${CGROUP_PATH}/pids.max"
sudo cat "/sys/fs/cgroup${CGROUP_PATH}/cpu.stat"
sudo cat "/sys/fs/cgroup${CGROUP_PATH}/memory.events"

docker stats kernel-client kernel-api
~~~

Expect approximately 1 CPU of quota, 536870912 bytes hard memory limit and 128 tasks for the API. Quota period and effective parent limits may vary. Press Ctrl+C to exit stats.

## 7. Capture packets on the bridge

Terminal 1:

~~~bash
sudo tcpdump -i br-navi-lab -nn 'tcp port 8080'
~~~

Terminal 2:

~~~bash
docker exec kernel-client wget -qO- http://api:8080/
~~~

Expect a TCP exchange between 172.20.0.2 and 172.20.0.3. You may also inspect individual veth interfaces if needed. Stop capture using Ctrl+C.

## 8. Cleanup

Only remove the lab resources you created:

~~~bash
docker rm -f kernel-client kernel-api
docker network rm kernel-lab-net
~~~

The sample commands assume rootful native Linux Docker Engine and were reviewed but not executed against a live Docker host.
