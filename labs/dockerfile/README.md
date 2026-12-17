# Lab — Build an image from a Dockerfile

See the [annotated Dockerfile and private registry guide](../../docs/dockerfile-and-registries.md).

Run the following from this directory (make sure port 8080 is free).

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
docker rm -f hello-web
~~~

Alternatively, run the same local image with Compose:

~~~bash
docker compose up -d
curl http://localhost:8080
docker compose down
~~~

Change index.html, rebuild with a new tag and create a new container to deploy the change. EXPOSE is documentation; -p is the publishing operation.

A private base image can be passed via `--build-arg BASE_IMAGE=REGISTRY/IMAGE:TAG`. Authenticate first and make sure the registry provides the image. Use a distinct output tag, optionally pointing to a writable hosted registry.
