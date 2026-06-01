package kubernetes.admission

deny[msg] {
    input.kind == "Deployment"
    container := input.spec.template.spec.containers[_]
    not container.securityContext.runAsNonRoot
    msg := sprintf("Container '%v' must run as non-root", [container.name])
}

deny[msg] {
    input.kind == "Deployment"
    container := input.spec.template.spec.containers[_]
    not container.resources.limits.memory
    msg := sprintf("Container '%v' must have memory limits", [container.name])
}

deny[msg] {
    input.kind == "Deployment"
    container := input.spec.template.spec.containers[_]
    image := container.image
    not endswith(image, ":latest")
    contains(image, "latest")
    msg := "Use of 'latest' image tag is not allowed in production"
}

deny[msg] {
    input.kind == "Deployment"
    not input.spec.template.spec.serviceAccountName
    msg := "Deployment must specify a serviceAccountName"
}
