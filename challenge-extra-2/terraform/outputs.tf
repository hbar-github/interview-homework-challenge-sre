output "namespaces" {
  value = [for ns in kubernetes_namespace.this : ns.metadata[0].name]
}

output "nginx_deployment_name" {
  value = kubernetes_deployment.nginx.metadata[0].name
}

output "nginx_service_name" {
  value = kubernetes_service.nginx.metadata[0].name
}
