# Kubernetes

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://kubernetes.io/ |
| Documentation | https://kubernetes.io/docs/home/ |
| GitHub | https://github.com/kubernetes/kubernetes |
| Version in Project | AWS EKS (managed K8s); Helm Chart v3 deployment |
| Layer | DevOps |
| License | Apache-2.0 |

## What Is It?

Kubernetes (K8s) is an open-source container orchestration platform for automating the deployment, scaling, and management of containerized applications. Core features:

- **Declarative Configuration**: Describe desired state through YAML manifests; K8s automatically ensures the actual state matches
- **Auto-scaling**: Automatically scales container replica counts based on load
- **Service Discovery & Load Balancing**: Built-in DNS and Service mechanisms that automatically route traffic to healthy Pods

## Why Was It Chosen?

Colleague AI consists of multiple microservice modules (FE, BE, Agent, PPTist, Processes) that need to run reliably in production. AWS EKS provides a managed K8s cluster.

| Feature | Kubernetes (EKS) | Docker Swarm | AWS ECS |
|------|-------------------|--------------|---------|
| Ecosystem | Richest | Limited | AWS ecosystem |
| Learning Curve | Steep | Gentle | Moderate |
| Auto-scaling | HPA/VPA/Cluster Autoscaler | Limited | Built-in |
| Service Mesh | Istio VirtualService | None | App Mesh |
| Cloud Vendor Lock-in | Portable | Portable | Locked to AWS |
| Project Suitability | Complete solution with Helm + Istio | Insufficient features | Feasible but less flexible |

## How Is It Used in the Project?

### Use Case 1: Helm Chart Deployment for Each Module

As seen from the Jenkinsfile, the project uses Helm Charts to manage K8s deployments. The deployment repository is a separate `colleague-devops` repository:

```groovy
// colleague-be/Jenkinsfile - Deploy to EKS stage
sh "helm upgrade -i -f env/helmchart/values-be.yaml \
    --set fullnameOverride=\"be-app\",\
    image.repository=$registry,\
    image.tag=\"be-$TAG_ENVIRONMENT-$BUILD_NUMBER\" \
    be-app -n services env/helmchart"
sh 'kubectl apply -f env/helmchart/virtualservice/be.yaml'
sh 'kubectl apply -f env/helmchart/destinationrule/be-destinationrule.yaml'
sh 'kubectl apply -f env/helmchart/service/be-service.yaml'
```

Each module has independent Helm values files and K8s resources:
- **FE**: `values-fe.yaml`, `fe.yaml` (VirtualService), `fe-service.yaml`, `fe-destinationrule.yaml`
- **BE**: `values-be.yaml`, `be.yaml` (VirtualService), `be-service.yaml`, `be-destinationrule.yaml`
- **PPTist**: `values-fe-ppt.yaml`, `fe-ppt.yaml` (VirtualService), `fe-ppt-service.yaml`

### Use Case 2: Istio Service Mesh and Traffic Management

The project uses Istio VirtualService and DestinationRule to manage inter-service traffic [Inferred]. As seen from the Jenkinsfile:

```groovy
// Dynamically replace domain names and environment tags
sh "sed -i 's|DOMAIN_NAME|$HOST_DOMAIN_NAME|g' env/helmchart/virtualservice/fe.yaml"
sh "sed -i 's|TAG_ENVIRONMENT|$TAG_ENVIRONMENT|g' env/helmchart/virtualservice/fe.yaml"
```

The Nginx configuration in K8s (`nginx-k8.conf`) uses cluster-internal DNS for service discovery:

```nginx
# colleague-fe/nginx-k8.conf
location /system/ {
  # Use K8s Service DNS names instead of Docker Compose service names
  proxy_pass http://micro-app-slides-service.services.svc.cluster.local/system/;
  proxy_set_header Host $host;
  proxy_set_header X-Real-IP $remote_addr;
}
```

### Use Case 3: Jenkins Running Builds in K8s

Jenkins itself runs within the K8s cluster, using the Kubernetes Plugin to dynamically create build Pods:

```yaml
# Pod template in Jenkinsfile
spec:
  restartPolicy: OnFailure
  serviceAccountName: jenkins-user
  tolerations:
  - key: "dedicated"
    operator: "Equal"
    value: "jenkins"      # Dedicated node pool for builds
    effect: "NoSchedule"
  containers:
  - name: kaniko
    image: gcr.io/kaniko-project/executor:debug
    resources:
      requests:
        memory: 5Gi       # FE builds require 5GB memory
        cpu: 1.0
```

## Key Concepts

1. **Namespace Isolation**: Jenkins runs in the `jenkins` namespace, application services in the `services` namespace, achieving resource isolation
2. **Helm Chart**: Uses Helm to templatize K8s resources, differentiating module configurations through `values-*.yaml` files
3. **Istio VirtualService**: Routes traffic based on domain names (e.g., `stage.colleague.ai`), supporting canary releases and traffic splitting [Inferred]
4. **Node Tolerations**: Schedules different types of Pods to dedicated nodes (jenkins nodes, services nodes) through tolerations
5. **Service DNS**: K8s internal service discovery uses the `<service>.<namespace>.svc.cluster.local` format

## Pitfalls & Lessons Learned

- **Dual Dockerfiles for FE**: The project maintains both `Dockerfile` (for Docker Compose) and `Dockerfile-k8` (for K8s), with the difference being the Nginx configuration file -- the K8s version uses cluster-internal DNS addresses
- **Node Pool Resource Planning**: FE build Pods request 5Gi memory, BE build Pods request 2Gi; the Jenkins node pool must have sufficient resources
- **Separate DevOps Repository**: K8s manifests and Helm Charts are stored in a separate `colleague-devops` repository (Bitbucket), separate from application code -- a common GitOps practice
- **ECR Authentication**: Kaniko uses `ecr-login` as the Docker credential store, integrating with AWS IAM roles for passwordless image pushing

## Further Learning

- [AWS EKS Documentation](https://docs.aws.amazon.com/eks/) - EKS managed K8s service
- [Helm Documentation](https://helm.sh/docs/) - K8s package manager
- [Istio Traffic Management](https://istio.io/latest/docs/concepts/traffic-management/) - Service mesh traffic management
- [Kubernetes Patterns](https://k8spatterns.io/) - K8s design patterns

## Related Technologies

- [Docker](./docker.md) - Container builds; K8s orchestrates Docker images
- [Jenkins](./jenkins.md) - CI/CD pipeline runs within K8s
- [Nginx](./nginx.md) - K8s version uses a specific Nginx configuration (nginx-k8.conf)
