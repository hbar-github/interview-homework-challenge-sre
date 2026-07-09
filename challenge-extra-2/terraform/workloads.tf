resource "kubernetes_deployment" "nginx" {
  metadata {
    name      = "nginx-deployment"
    namespace = kubernetes_namespace.this["orcrist"].metadata[0].name
    labels    = { app = "nginx" }
  }
  spec {
    replicas = var.nginx_replicas
    selector {
      match_labels = { app = "nginx" }
    }
    template {
      metadata {
        labels = { app = "nginx" }
      }
      spec {
        container {
          name  = "nginx"
          image = "nginx:latest"
          port {
            container_port = 80
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "nginx" {
  metadata {
    name      = "nginx-service"
    namespace = kubernetes_namespace.this["orcrist"].metadata[0].name
  }
  spec {
    selector = { app = "nginx" }
    port {
      port        = 80
      target_port = 80
      protocol    = "TCP"
    }
  }
}

locals {
  alpine_pods = {
    "pod-example-orcrist"     = "orcrist"
    "pod-example-integration" = "integration"
    "pod-example-monitoring"  = "monitoring"
  }
}

resource "kubernetes_pod" "alpine" {
  for_each = local.alpine_pods
  metadata {
    name      = each.key
    namespace = kubernetes_namespace.this[each.value].metadata[0].name
  }
  spec {
    container {
      name  = "pod"
      image = "alpine"
      args  = ["cat"]
      tty   = true
      stdin = true
    }
  }
}

resource "kubernetes_pod" "nginx_tools" {
  metadata {
    name      = "pod-nginx-tools"
    namespace = kubernetes_namespace.this["tools"].metadata[0].name
  }
  spec {
    container {
      name  = "pod"
      image = "nginx"
      port {
        name           = "web"
        container_port = 80
        protocol       = "TCP"
      }
    }
  }
}
