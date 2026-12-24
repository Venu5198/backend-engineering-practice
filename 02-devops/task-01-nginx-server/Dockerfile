FROM nginx:alpine

# Remove default config so only our explicit config is active
RUN rm /etc/nginx/conf.d/default.conf

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY html/ /usr/share/nginx/html/

EXPOSE 80

# Keep NGINX in foreground so Docker tracks the process properly
CMD ["nginx", "-g", "daemon off;"]
