# Compose: web and backend

Run in this directory with a free host port 8080:

~~~bash
docker compose config
docker compose up -d
docker compose ps
curl http://localhost:8080/
curl http://localhost:8080/api/
docker compose logs web backend
docker compose exec web wget -qO- http://backend:8000/
~~~

If the backend is still starting, retry the request. depends_on controls start order, not readiness. The Python HTTP server is for this lab only. NGINX resolves the backend service name; if you recreate just the backend with a changed address, restart NGINX for this simple configuration.

Demonstrate persistence:

~~~bash
docker compose exec backend sh -c 'echo Persistent-data > /data/index.html'
docker compose down
docker compose up -d
curl http://localhost:8080/api/
# Expected: Persistent-data (retry after startup).
docker compose down
~~~

The web port binds to loopback. For intentional LAN access, change the mapping to "8080:80", verify the host firewall and only allow trusted clients. The backend is not published. To erase the lab's persistent data, run docker compose down -v; this is destructive.
