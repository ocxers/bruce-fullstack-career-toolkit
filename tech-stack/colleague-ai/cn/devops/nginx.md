# Nginx

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://nginx.org/ |
| 官方文档 | https://nginx.org/en/docs/ |
| GitHub | https://github.com/nginx/nginx |
| 项目中的版本 | nginx:stable-alpine（Docker 镜像） |
| 所属层级 | DevOps |
| 许可证 | BSD-2-Clause |

## 是什么？

Nginx 是一个高性能的 HTTP 服务器和反向代理服务器，也可用作负载均衡器和 HTTP 缓存。核心特点：

- **事件驱动架构**：异步非阻塞的 I/O 模型，单机可处理数万并发连接
- **反向代理**：将客户端请求转发到后端服务，支持 HTTP、WebSocket、gRPC 等协议
- **静态文件服务**：高效地直接提供 HTML、CSS、JS 等静态资源

## 为什么选它？

Colleague AI 前端是 React SPA，需要一个高效的静态文件服务器；后端 API 需要反向代理、负载均衡和 SSL 终止。

| 特性 | Nginx | Caddy | Traefik |
|------|-------|-------|---------|
| 性能 | 极高 | 高 | 高 |
| 配置方式 | 配置文件 | Caddyfile / API | 标签/API |
| SSL 证书 | 手动或 Let's Encrypt | 自动 HTTPS | 自动 HTTPS |
| 负载均衡 | 内置 upstream | 内置 | 内置 |
| K8s Ingress | NGINX Ingress Controller | 不常用 | 原生支持 |
| 项目适用性 | 已深度使用，多种配置文件 | 简单场景更便捷 | 动态服务发现更好 |

## 在项目中怎么用的？

### 使用场景 1：前端 SPA 静态文件服务

前端 React 应用构建后通过 Nginx 提供服务。项目有三套 Nginx 配置，分别用于不同环境：

**Docker Compose 环境（nginx.conf）**：
```nginx
# colleague-fe/nginx.conf
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;

    # 微前端子应用代理（PPTist slides 编辑器）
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

**K8s 环境（nginx-k8.conf）**：
```nginx
# 唯一区别：使用 K8s Service DNS 代替 Docker Compose 服务名
location /system/ {
  proxy_pass http://micro-app-slides-service.services.svc.cluster.local/system/;
}
```

两套配置的关键区别在于微前端 PPTist 的代理地址：Docker Compose 中使用服务名 `micro-app-slides`，K8s 中使用完整的集群 DNS `micro-app-slides-service.services.svc.cluster.local`。

### 使用场景 2：后端 API 反向代理与负载均衡

后端通过 Nginx 进行负载均衡，将流量分发到三个 Express 实例：

```nginx
# colleague-be/nginx.conf
upstream api-thecolleague {
  ip_hash;                    # 基于 IP 的会话保持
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
    # WebSocket 支持（Socket.IO 需要）
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_http_version 1.1;
    proxy_pass http://api-thecolleague;
  }
}
```

### 使用场景 3：前端外部代理（SSL 终止 + 负载均衡）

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

### 使用场景 4：微前端子应用（PPTist）

PPTist 作为微前端子应用，有独立的 Nginx 配置，添加了 CORS 头：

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

## 关键概念

1. **ip_hash 负载均衡**：基于客户端 IP 的会话粘滞，确保同一用户始终路由到同一后端实例——对 Socket.IO 的 WebSocket 连接至关重要
2. **SPA Fallback**：`try_files $uri @rewrites` + `rewrite ^(.+)$ /index.html last` 实现 React Router 的客户端路由支持
3. **Gzip 压缩**：配置了全面的 MIME 类型压缩（CSS、JS、JSON、SVG、字体等），减少传输体积
4. **限流保护**：`limit_req_zone` 对 API 和 Web 分别设置 10r/s 的速率限制，防止恶意请求
5. **HTTP/2 + SSL**：外部访问启用 HTTP/2 和 SSL，配合 HSTS 头增强安全性

## 踩坑与经验

- **index.html 缓存策略**：SPA 的 index.html 必须设置 `no-cache, no-store`，而其他静态资源可以设置长期缓存（因为有 hash 指纹）
- **WebSocket 代理头**：Socket.IO 需要 `Upgrade` 和 `Connection "upgrade"` 头以及 `proxy_http_version 1.1`，缺少任一项都会导致 WebSocket 降级为 polling
- **client_max_body_size**：API 服务设置为 100M 以支持大文件上传，前端内部服务设为 128k 因为不直接处理上传
- **微前端 CORS**：PPTist 作为子应用需要 `Access-Control-Allow-Origin *`，否则主应用加载子应用资源时会被浏览器拦截
- **K8s vs Docker 配置分离**：同一应用维护两套 Nginx 配置（nginx.conf 和 nginx-k8.conf），核心区别仅在代理地址格式

## 延伸学习

- [Nginx Beginner's Guide](https://nginx.org/en/docs/beginners_guide.html) - 官方入门指南
- [Nginx Reverse Proxy](https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/) - 反向代理配置
- [Nginx Load Balancing](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/) - 负载均衡详解
- [WebSocket Proxying](https://nginx.org/en/docs/http/websocket.html) - WebSocket 代理配置

## 关联技术

- [Docker](./docker.md) - Nginx 镜像用于前端多阶段构建的最终阶段
- [Express](../backend/express.md) - Nginx 反向代理到 Express 后端服务
- [Socket.IO](../backend/socket-io.md) - Nginx 需要特殊配置以支持 WebSocket 代理
