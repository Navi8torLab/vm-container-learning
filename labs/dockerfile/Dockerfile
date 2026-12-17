ARG BASE_IMAGE=docker.io/library/nginx:alpine
FROM ${BASE_IMAGE}
LABEL maintainer="Navi8torLab"
COPY index.html /usr/share/nginx/html/index.html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
