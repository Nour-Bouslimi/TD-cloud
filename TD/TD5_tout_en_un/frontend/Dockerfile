FROM nginx:latest

COPY index.html /usr/share/nginx/html/
COPY app.js /usr/share/nginx/html/

# URL du backend
ENV API_URL=http://localhost:5000

EXPOSE 80


CMD ["/bin/sh", "-c", "echo \"window.API_URL='${API_URL}';\" > /usr/share/nginx/html/config.js && exec nginx -g 'daemon off;'"]