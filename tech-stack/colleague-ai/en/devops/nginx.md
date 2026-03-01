# Nginx

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://nginx.org/ |
| Documentation | https://nginx.org/en/docs/ |
| GitHub | https://github.com/nginx/nginx |
| Version in Project | nginx:stable-alpine (Docker image) |
| Layer | DevOps |
| License | BSD-2-Clause |

## What Is It?

Nginx is a high-performance HTTP server and reverse proxy server, also usable as a load balancer and HTTP cache. Core features:

- **Event-driven Architecture**: Asynchronous non-blocking I/O model, capable of handling tens of thousands of concurrent connections on a single machine
- **Reverse Proxy**: Forwards client requests to backend services, supporting HTTP, WebSocket, gRPC, and other protocols
- **Static File Serving**: Efficiently serves static resources such as HTML, CSS, and JS directly

## Why Was It Chosen?

Colleague AI's frontend is a React SPA that needs an efficient static file server; the backend API requires reverse proxying, load balancing, and SSL termination.

| Feature | Nginx | Caddy | Traefik |
|------|-------|-------|---------|
| Performance | Very high | High | High |
| Configuration | Config files | Caddyfile / API | Labels/API |
| SSL Certificates | Manual or Let's Encrypt | Automatic HTTPS | Automatic HTTPS |
| Load Balancing | Built-in upstream | Built-in | Built-in |
| K8s Ingress | NGINX Ingress Controller | Uncommon | Native support |
| Project Suitability | Deeply integrated, multiple config files | More convenient for simple scenarios | Better for dynamic service discovery |

## How Is It Used in the Project?

### Use Case 1: Frontend SPA Static File Serving

The frontend React application is served through Nginx after being built. The project has three sets of Nginx configurations for different environments:

**Docker Compose Environment (nginx.conf)**:
```nginx
# colleague-fe/nginx.conf
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;

    # Micro-frontend sub-app proxy (PPTist slides editor)
    location /system/ {
      proxy_pass http://micro-app-slides/system/;
      proxy_set_header Host $host;
      proxy_set_header X-Real-IP $remote_addr;
      proxy_http_version 1.1;
      proxy_cache_bypass $http_upgrade;
      proxy_buffering off;
    }

    location / {
      if ($uri = '/index.html') {
        add_header Cache-Control "no-cache, no-store";
        expires -1;
      }
      try_files $uri @rewrites;
    }

    location @rewrites {
      rewrite ^(.+)$ /index.html last;  # SPA fallback
    }
}
```

**K8s Environment (nginx-k8.conf)**:
```nginx
# The only difference: uses K8s Service DNS instead of Docker Compose service names
location /system/ {
  proxy_pass http://micro-app-slides-service.services.svc.cluster.local/system/;
}
```

The key difference between the two configurations is the proxy address for the micro-frontend PPTist: Docker Compose uses the service name `micro-app-slides`, while K8s uses the full cluster DNS `micro-app-slides-service.services.svc.cluster.local`.

### Use Case 2: Backend API Reverse Proxy and Load Balancing

The backend uses Nginx for load balancing, distributing traffic across three Express instances:

```nginx
# colleague-be/nginx.conf
upstream api-thecolleague {
  ip_hash;                    # IP-based session persistence
  server 127.0.0.1:4007;
  server 127.0.0.1:4008;
  server 127.0.0.1:4009;
}

limit_req_zone $binary_remote_addr zone=api-ip:10m rate=10r/s;

server {
  server_name stage-api.colleague.ai;
  listen 443 http2 ssl;
  ssl_certificate /etc/nginx/cert/ssl-colleague.ai.crt;
  ssl_certificate_key /etc/nginx/cert/ssl-colleague.ai.key;
  client_max_body_size 100M;

  gzip on;
  gzip_types text/plain application/json;

  location @proxy {
    limit_req zone=api-ip burst=15 delay=15;
    # WebSocket support (required by Socket.IO)
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_http_version 1.1;
    proxy_pass http://api-thecolleague;
  }
}
```

### Use Case 3: Frontend External Proxy (SSL Termination + Load Balancing)

```nginx
# colleague-fe/nginx-external.conf
upstream web-thecolleague {
  ip_hash;
  server 127.0.0.1:3001;
  server 127.0.0.1:3002;
  server 127.0.0.1:3003;
}

server {
  server_name stage.colleague.ai;
  listen 443 http2 ssl;
  ssl_certificate /etc/nginx/cert/ssl-colleague.ai.crt;
  ssl_certificate_key /etc/nginx/cert/ssl-colleague.ai.key;
  add_header Strict-Transport-Security max-age=500;

  location @proxy {
    limit_req zone=web-ip burst=15 delay=10;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_http_version 1.1;
    proxy_pass http://web-thecolleague;
  }
}
```

### Use Case 4: Micro-frontend Sub-app (PPTist)

PPTist, as a micro-frontend sub-app, has its own independent Nginx configuration with CORS headers added:

```nginx
# colleague-pptist/nginx.conf
server {
  listen 80;
  root /usr/share/nginx/html;
  add_header Access-Control-Allow-Origin *;
  add_header Access-Control-Allow-Methods 'GET, POST, OPTIONS';
  add_header Access-Control-Allow-Headers 'DNT,X-Mx-ReqToken,...,Authorization';

  location / {
    try_files $uri $uri/ /index.html;
  }
}
```

## Key Concepts

1. **ip_hash Load Balancing**: IP-based session stickiness ensures the same user is always routed to the same backend instance -- critical for Socket.IO WebSocket connections
2. **SPA Fallback**: `try_files $uri @rewrites` + `rewrite ^(.+)$ /index.html last` enables client-side routing support for React Router
3. **Gzip Compression**: Configured with comprehensive MIME type compression (CSS, JS, JSON, SVG, fonts, etc.), reducing transfer size
4. **Rate Limiting**: `limit_req_zone` sets 10r/s rate limits for both API and Web separately, protecting against malicious requests
5. **HTTP/2 + SSL**: External access enables HTTP/2 and SSL, combined with HSTS headers for enhanced security

## Pitfalls & Lessons Learned

- **index.html Caching Strategy**: The SPA's index.html must be set to `no-cache, no-store`, while other static assets can have long-term caching (since they have hash fingerprints)
- **WebSocket Proxy Headers**: Socket.IO requires `Upgrade` and `Connection "upgrade"` headers along with `proxy_http_version 1.1`; missing any one of these will cause WebSocket to fall back to polling
- **client_max_body_size**: The API service is set to 100M to support large file uploads; the frontend internal service is set to 128k since it doesn't handle uploads directly
- **Micro-frontend CORS**: PPTist as a sub-app requires `Access-Control-Allow-Origin *`, otherwise the browser will block the main application from loading sub-app resources
- **K8s vs Docker Config Separation**: The same application maintains two sets of Nginx configurations (nginx.conf and nginx-k8.conf), with the core difference being only the proxy address format

## Further Learning

- [Nginx Beginner's Guide](https://nginx.org/en/docs/beginners_guide.html) - Official beginner's guide
- [Nginx Reverse Proxy](https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/) - Reverse proxy configuration
- [Nginx Load Balancing](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/) - Load balancing in detail
- [WebSocket Proxying](https://nginx.org/en/docs/http/websocket.html) - WebSocket proxy configuration

## Related Technologies

- [Docker](./docker.md) - Nginx image used in the final stage of frontend multi-stage builds
- [Express](../backend/express.md) - Nginx reverse proxies to Express backend services
- [Socket.IO](../backend/socket-io.md) - Nginx requires special configuration to support WebSocket proxying
