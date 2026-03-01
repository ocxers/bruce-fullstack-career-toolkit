# Kubernetes

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://kubernetes.io/ |
| 官方文档 | https://kubernetes.io/docs/home/ |
| GitHub | https://github.com/kubernetes/kubernetes |
| 项目中的版本 | AWS EKS（托管 K8s）；Helm Chart v3 部署 |
| 所属层级 | DevOps |
| 许可证 | Apache-2.0 |

## 是什么？

Kubernetes（K8s）是一个开源的容器编排平台，用于自动化容器化应用的部署、扩展和管理。核心特点：

- **声明式配置**：通过 YAML 清单描述期望状态，K8s 自动确保实际状态与之匹配
- **自动伸缩**：根据负载自动扩缩容器副本数量
- **服务发现与负载均衡**：内置 DNS 和 Service 机制，自动路由流量到健康的 Pod

## 为什么选它？

Colleague AI 包含多个微服务模块（FE、BE、Agent、PPTist、Processes），需要在生产环境中可靠运行。AWS EKS 提供了托管的 K8s 集群。

| 特性 | Kubernetes (EKS) | Docker Swarm | AWS ECS |
|------|-------------------|--------------|---------|
| 生态系统 | 最丰富 | 有限 | AWS 生态 |
| 学习曲线 | 较陡 | 平缓 | 中等 |
| 自动伸缩 | HPA/VPA/Cluster Autoscaler | 有限 | 内置 |
| 服务网格 | Istio VirtualService | 无 | App Mesh |
| 云厂商锁定 | 可移植 | 可移植 | 锁定 AWS |
| 项目适用性 | Helm + Istio 完整方案 | 功能不足 | 可行但灵活性差 |

## 在项目中怎么用的？

### 使用场景 1：Helm Chart 部署各模块

从 Jenkinsfile 中可以看出，项目使用 Helm Chart 管理 K8s 部署。部署仓库为独立的 `colleague-devops` 仓库：

```groovy
// colleague-be/Jenkinsfile - Deploy to EKS 阶段
sh "helm upgrade -i -f env/helmchart/values-be.yaml \
    --set fullnameOverride=\"be-app\",\
    image.repository=$registry,\
    image.tag=\"be-$TAG_ENVIRONMENT-$BUILD_NUMBER\" \
    be-app -n services env/helmchart"
sh 'kubectl apply -f env/helmchart/virtualservice/be.yaml'
sh 'kubectl apply -f env/helmchart/destinationrule/be-destinationrule.yaml'
sh 'kubectl apply -f env/helmchart/service/be-service.yaml'
```

每个模块有独立的 Helm values 文件和 K8s 资源：
- **FE**：`values-fe.yaml`、`fe.yaml`（VirtualService）、`fe-service.yaml`、`fe-destinationrule.yaml`
- **BE**：`values-be.yaml`、`be.yaml`（VirtualService）、`be-service.yaml`、`be-destinationrule.yaml`
- **PPTist**：`values-fe-ppt.yaml`、`fe-ppt.yaml`（VirtualService）、`fe-ppt-service.yaml`

### 使用场景 2：Istio 服务网格与流量管理

项目使用 Istio VirtualService 和 DestinationRule 管理服务间流量 [推断]。从 Jenkinsfile 可以看出：

```groovy
// 动态替换域名和环境标记
sh "sed -i 's|DOMAIN_NAME|$HOST_DOMAIN_NAME|g' env/helmchart/virtualservice/fe.yaml"
sh "sed -i 's|TAG_ENVIRONMENT|$TAG_ENVIRONMENT|g' env/helmchart/virtualservice/fe.yaml"
```

K8s 中的 Nginx 配置（`nginx-k8.conf`）使用集群内部 DNS 进行服务发现：

```nginx
# colleague-fe/nginx-k8.conf
location /system/ {
  # 使用 K8s Service DNS 名称而非 Docker Compose 的服务名
  proxy_pass http://micro-app-slides-service.services.svc.cluster.local/system/;
  proxy_set_header Host $host;
  proxy_set_header X-Real-IP $remote_addr;
}
```

### 使用场景 3：Jenkins 在 K8s 中运行构建

Jenkins 本身运行在 K8s 集群中，使用 Kubernetes Plugin 动态创建构建 Pod：

```yaml
# Jenkinsfile 中的 Pod 模板
spec:
  restartPolicy: OnFailure
  serviceAccountName: jenkins-user
  tolerations:
  - key: "dedicated"
    operator: "Equal"
    value: "jenkins"      # 专用节点池用于构建
    effect: "NoSchedule"
  containers:
  - name: kaniko
    image: gcr.io/kaniko-project/executor:debug
    resources:
      requests:
        memory: 5Gi       # FE 构建需要 5GB 内存
        cpu: 1.0
```

## 关键概念

1. **Namespace 隔离**：Jenkins 在 `jenkins` namespace，应用服务在 `services` namespace，实现资源隔离
2. **Helm Chart**：使用 Helm 模板化 K8s 资源，通过 `values-*.yaml` 区分不同模块配置
3. **Istio VirtualService**：基于域名路由流量（如 `stage.colleague.ai`），支持灰度发布和流量分割 [推断]
4. **Node Tolerations**：通过 tolerations 将不同类型的 Pod 调度到专用节点（jenkins 节点、services 节点）
5. **Service DNS**：K8s 内部通过 `<service>.<namespace>.svc.cluster.local` 格式进行服务发现

## 踩坑与经验

- **FE 的双 Dockerfile**：项目维护了 `Dockerfile`（Docker Compose 用）和 `Dockerfile-k8`（K8s 用），区别在于 Nginx 配置文件——K8s 版本使用集群内部 DNS 地址
- **节点池资源规划**：FE 构建 Pod 请求 5Gi 内存，BE 构建请求 2Gi，需要确保 Jenkins 节点池有足够资源
- **DevOps 仓库分离**：K8s 清单和 Helm Chart 存放在独立的 `colleague-devops` 仓库（Bitbucket），与应用代码分离，这是 GitOps 的常见实践
- **ECR 认证**：Kaniko 使用 `ecr-login` 作为 Docker 认证存储，与 AWS IAM 角色集成实现免密推送

## 延伸学习

- [AWS EKS Documentation](https://docs.aws.amazon.com/eks/) - EKS 托管 K8s 服务
- [Helm Documentation](https://helm.sh/docs/) - K8s 包管理器
- [Istio Traffic Management](https://istio.io/latest/docs/concepts/traffic-management/) - 服务网格流量管理
- [Kubernetes Patterns](https://k8spatterns.io/) - K8s 设计模式

## 关联技术

- [Docker](./docker.md) - 容器构建，K8s 编排 Docker 镜像
- [Jenkins](./jenkins.md) - CI/CD 流水线运行在 K8s 中
- [Nginx](./nginx.md) - K8s 版本使用特定的 Nginx 配置（nginx-k8.conf）
