# Dockerfiles & container registries

**Navi8torLab · Learn • Experiment • Automate**

[Return to the main guide](../README.md)

## 1. What is a Dockerfile?

A Dockerfile is a text file named `Dockerfile` containing build instructions for a reusable image. The builder reads the file and a **build context** (the files it can access), pulls a base image when needed, executes build instructions and produces an image. Docker runs containers from that image.

![Annotated Dockerfile with build-time and runtime notes](../diagrams/06-dockerfile-annotated.png)

| Instruction | Purpose |
|---|---|
| ARG | Build parameter; usable before FROM for selecting the base image |
| FROM | Begin a build stage from a base image |
| LABEL | Store image metadata |
| WORKDIR | Set working directory for subsequent instructions |
| RUN | Execute a command during build, such as installing dependencies |
| COPY | Copy files from build context or another stage |
| ADD | Copy with additional features such as local tar extraction |
| ENV | Set environment variables available to subsequent instructions and containers |
| USER | Set user for subsequent RUN and runtime instructions |
| EXPOSE | Document intended container port; does not publish it |
| ENTRYPOINT | Define the main runtime executable |
| CMD | Default runtime command or default arguments to ENTRYPOINT |

A Dockerfile is not equivalent to a Compose file: a Dockerfile builds an image; Compose declares how containers, volumes, networks and ports should be deployed. An image contains application files and dependencies, not an independent guest kernel.

## 2. Create a Dockerfile and build a website

The [included lab](../labs/dockerfile/README.md) provides these files:

~~~text
labs/dockerfile/
├── Dockerfile
├── .dockerignore
├── index.html
├── compose.yaml
└── README.md
~~~

Create a project directory and a file called `Dockerfile` (no extension). Add this website to `index.html`:

~~~html
<!doctype html>
<html lang="en">
  <head><meta charset="utf-8"><title>Navi8torLab</title></head>
  <body><h1>Hello from a Docker container!</h1></body>
</html>
~~~

Create the Dockerfile:

~~~dockerfile
ARG BASE_IMAGE=docker.io/library/nginx:alpine
FROM ${BASE_IMAGE}
LABEL maintainer="Navi8torLab"
COPY index.html /usr/share/nginx/html/index.html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
~~~

The NGINX base image includes the web server and its entrypoint; CMD supplies the default command to run, keeping NGINX in the foreground. A separate RUN step is unnecessary for this static website. Add `.dockerignore` to exclude unneeded files, credentials and local configuration from the build context. Never put credentials in ARG, ENV, image layers or Git.

From the lab directory:

~~~bash
docker build \
  -t navi8torlab/hello-web:1.0 \
  .

docker image ls
docker history navi8torlab/hello-web:1.0

docker run -d \
  --name hello-web \
  -p 127.0.0.1:8080:80 \
  navi8torlab/hello-web:1.0

curl http://localhost:8080
docker logs hello-web
docker rm -f hello-web
~~~

The final dot is the build context. Use `-f path/to/Dockerfile` for a non-default file. The example uses loopback-only exposure for safety; bind to trusted network interfaces deliberately when LAN access is needed.

### Build time versus runtime
- FROM, COPY and RUN determine the content or build outcome of the image.
- ARG selects build inputs; it is not automatically an environment variable in the final container.
- CMD, ENTRYPOINT, ENV and EXPOSE are image configuration that affects defaults at runtime. LABEL stores metadata.
- Runtime command, environment, mounts and published ports can be configured when creating a container.

Production: pin reviewed image versions and preferably digests, use small maintained base images, scan for vulnerabilities, reduce privileges and rebuild to patch. Use multi-stage builds to separate build tools from runtime assets. Use BuildKit secret mounts for temporary credentials instead of build arguments.

## 3. Use an alternative container registry

An image reference identifies a registry, repository path and tag or digest:

~~~text
registry.example.com:5000/project/image:1.0
|---- registry endpoint ---| project/image |tag|
~~~

When a hostname is omitted, Docker defaults to Docker Hub. Examples (availability and permission depend on the registry):

| Registry | Example |
|---|---|
| Docker Hub | docker.io/library/nginx:alpine |
| Red Hat | registry.access.redhat.com/ubi9/ubi:latest |
| Quay | quay.io/organization/image:1.0 |
| GitHub Container Registry | ghcr.io/organization/image:1.0 |
| GitLab | registry.gitlab.com/group/project/image:1.0 |
| AWS ECR | ACCOUNT.dkr.ecr.REGION.amazonaws.com/image:1.0 |
| Nexus / Harbor | registry.example.com:5000/project/image:1.0 |

**Input registry vs. output registry:** FROM selects where the base image comes from. The build tag (-t), docker tag and docker push select where your finished image is sent. They are independent.

Directly select a registry in FROM, or use the configurable BASE_IMAGE argument in the included Dockerfile:

~~~bash
docker login devops-nexus.navi8torlab.com:5002

docker build \
  --build-arg BASE_IMAGE=devops-nexus.navi8torlab.com:5002/library/nginx:alpine \
  -t navi8torlab/hello-web:1.0 \
  .
~~~

An image must be present on that endpoint or retrievable through its proxy. Tags in this learning lab are illustrative and mutable.

## 4. Navi8torLab reference architecture

![Navi8torLab private registry architecture](../diagrams/07-navi8torlab-registry.png)

Use Nexus Repository as the centralized image distribution platform. Suggested logical repository design and example connector ports:

| Repository | Type | Example TLS endpoint | Access |
|---|---|---|---|
| docker-hosted | Hosted | devops-nexus.navi8torlab.com:5000 | CI push; authorized pull |
| docker-proxy | Proxy | devops-nexus.navi8torlab.com:5001 | Cache approved Docker Hub images when upstream is reachable |
| docker-group | Group | devops-nexus.navi8torlab.com:5002 | Pull from hosted and proxy members |

Ports are **illustrative**, not verified live or configured automatically. Use Nexus's appropriate Docker connector configuration or TLS reverse proxy to route these endpoints. Do not substitute the Nexus web UI URL for the Docker registry endpoint. Configure Docker Bearer Token Realm as required and repository-level permissions.

Recommended workflow:
1. CI runner pulls the approved base image through the group or from a pre-staged hosted image.
2. Builds, tests and scans the application image.
3. Pushes a versioned image into the writable hosted endpoint.
4. Docker Compose or Kubernetes pulls via the group endpoint (or hosted directly).
5. Argo CD synchronizes the Git manifests referencing approved tags/digests; the Kubernetes node runtime actually pulls images.

### Tag and push an application

Run from the Dockerfile lab after a successful build:

~~~bash
HOSTED=devops-nexus.navi8torlab.com:5000
GROUP=devops-nexus.navi8torlab.com:5002

docker login "$HOSTED"

docker tag \
  navi8torlab/hello-web:1.0 \
  "$HOSTED/navi8torlab/hello-web:1.0"

docker push "$HOSTED/navi8torlab/hello-web:1.0"

docker login "$GROUP"
docker pull "$GROUP/navi8torlab/hello-web:1.0"
~~~

A group endpoint is for pulls in this design; push to hosted. Group membership must include hosted, and the image path should not conflict with any proxy member.

### Use the image with Docker Compose

The included Compose example supports the WEB_IMAGE environment variable:

~~~bash
export WEB_IMAGE=devops-nexus.navi8torlab.com:5002/navi8torlab/hello-web:1.0
docker compose pull
docker compose up -d
curl http://localhost:8080
docker compose down
~~~

### Kubernetes / Argo CD

In your manifest or Helm values, reference the registry image:

~~~yaml
containers:
  - name: web
    image: devops-nexus.navi8torlab.com:5002/navi8torlab/hello-web:1.0
    ports:
      - containerPort: 80
imagePullSecrets:
  - name: nexus-pull
~~~

This is a Pod spec fragment, not a standalone manifest. For authentication, provision the `nexus-pull` Secret in the workload namespace (type kubernetes.io/dockerconfigjson) through your secure process, such as Vault + External Secrets Operator. Never store plaintext registry credentials in Git. The Kubernetes node runtime (containerd for your lab) must trust the internal CA and reach the registry. Docker daemon CA configuration alone does not configure containerd. Manage its registry trust using the supported containerd version's configuration.

### Trust your internal CA on Linux Docker Engine

Assuming root-ca.crt is your verified CA certificate and the endpoint uses TLS, configure each endpoint (repeat for :5000 and :5002 as used):

~~~bash
REGISTRY=devops-nexus.navi8torlab.com:5002
sudo mkdir -p "/etc/docker/certs.d/$REGISTRY"
sudo install -m 0644 root-ca.crt \
  "/etc/docker/certs.d/$REGISTRY/ca.crt"
~~~

Use the actual CA chain required by your registry; the directory must match the hostname and non-default port. Plan a Docker daemon restart if needed. A separately configured BuildKit builder may also require registry CA configuration. Test with `docker login` and `docker pull`. Prefer CA trust rather than insecure-registry settings. Use authenticated TLS, least-privilege accounts and credential helpers.

### Option: air-gapped deployments

A proxy is not a replacement for an offline registry. On a connected, authorized staging host, pull and verify approved images, then export them or use a registry-sync process. Transfer through the approved air-gap process, import on the isolated side and push to hosted. Include every required platform image, build-time dependency, and application image; verify image digests and architecture. For multi-platform images, use a registry copy workflow preserving manifests rather than assuming docker save/load captures every platform.

Example single-platform transfer (use a connected host and an authorized transfer process):

~~~bash
docker pull docker.io/library/nginx:alpine
docker save -o nginx-alpine.tar docker.io/library/nginx:alpine
sha256sum nginx-alpine.tar > nginx-alpine.tar.sha256

# Isolated side, after approved transfer:
sha256sum -c nginx-alpine.tar.sha256
docker load -i nginx-alpine.tar

HOSTED=devops-nexus.navi8torlab.com:5000
docker login "$HOSTED"
docker tag docker.io/library/nginx:alpine "$HOSTED/library/nginx:alpine"
docker push "$HOSTED/library/nginx:alpine"
~~~

Then set BASE_IMAGE to the hosted or group reference. The static NGINX lab requires no package repository during build. For other apps, mirror OS package repos, language dependencies and required builder images; avoid relying on external Dockerfile frontend images in isolated builds.

## 5. Verify and troubleshoot

| Symptom | Check |
|---|---|
| pull access denied / unauthorized | Login to correct endpoint; repository permission; image path |
| x509 unknown authority | CA trust for the Docker daemon, builder or node runtime |
| connection refused / timeout | DNS, connector port, reverse proxy, firewall and routing |
| manifest unknown | Tag or digest exists; group membership |
| no matching manifest | Image supports target OS/CPU architecture |
| Image builds, web port unreachable | Container logs; application listening; host port mapping |
| Build cannot COPY file | Build context and .dockerignore |

Review: Which instruction sets the base image? FROM. Which selects output registry? The image tag. Does EXPOSE open a host port? No. Which Nexus repository receives pushes? The hosted repository.

## References
- [Dockerfile overview](https://docs.docker.com/build/concepts/dockerfile/)
- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- [Build context](https://docs.docker.com/build/concepts/context/)
- [Image naming and tags](https://docs.docker.com/reference/cli/docker/image/tag/)
- [Registry authentication](https://docs.docker.com/reference/cli/docker/login/)
- [Registry CA certificates](https://docs.docker.com/engine/security/certificates/)
- [BuildKit configuration](https://docs.docker.com/build/buildkit/configure/)
- [Nexus Docker authentication](https://help.sonatype.com/en/docker-authentication.html)
- [Nexus Docker proxy repository](https://help.sonatype.com/en/proxy-repository-for-docker.html)
