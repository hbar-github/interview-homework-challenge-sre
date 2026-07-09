variable "kubeconfig_path" {
  description = "Path to the kubeconfig file used to reach the target cluster"
  type        = string
  default     = "~/.kube/kind-sre-challenge.yaml"
}

variable "kube_context" {
  description = "kubeconfig context to use"
  type        = string
  default     = "kind-sre-challenge"
}

variable "namespaces" {
  description = "Namespaces to create, mirroring challenge-extra-1/manifests/00-namespaces.yml"
  type        = list(string)
  default     = ["collector", "integration", "orcrist", "monitoring", "tools"]
}

variable "nginx_replicas" {
  description = "Replica count for the orcrist nginx deployment"
  type        = number
  default     = 3
}
