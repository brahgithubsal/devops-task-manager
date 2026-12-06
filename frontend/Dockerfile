# ============================================================
# DevOps Task Manager — Frontend Dockerfile
# Multi-stage: Angular build → Nginx serving
# ============================================================

# --- Stage 1: Build Angular ---
FROM node:20-alpine AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build -- --configuration=production

# --- Stage 2: Serve with Nginx ---
FROM nginx:1.27-alpine AS production

# Remove default nginx config
RUN rm /etc/nginx/conf.d/default.conf

# Copy custom nginx config
# nginx.conf is a template: the nginx image runs envsubst on it at startup
# (NGINX_LOCAL_RESOLVERS = DNS server from /etc/resolv.conf: Docker DNS or kube-dns)
COPY nginx.conf /etc/nginx/templates/default.conf.template
ENV NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1
# Backend host: "backend" in Docker Compose; overridden with the full service DNS name in Kubernetes
ENV BACKEND_HOST=backend

# Copy built Angular app from builder
COPY --from=builder /app/dist/devops-task-manager-frontend/browser /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
