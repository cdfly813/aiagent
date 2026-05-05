"""
DevOps Agent - Handles K8S configuration and Helm chart generation
"""

import asyncio
import yaml
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
import time

from core.agent import BaseAgent, AgentSkill, AgentResponse, AgentStatus
from core.config import Settings


class DevOpsAgent(BaseAgent):
    """DevOps agent for K8S management and Helm chart generation"""
    
    def __init__(self, agent_id: str, name: str, description: str = ""):
        super().__init__(agent_id, name, description)
        self.settings = None
        self.k8s_knowledge_base = {}
        self.helm_templates = {}
        
    async def initialize(self) -> bool:
        """Initialize the DevOps agent"""
        try:
            self.settings = Settings()
            
            # Load K8S knowledge base
            await self._load_k8s_knowledge()
            
            # Load Helm templates
            await self._load_helm_templates()
            
            # Register skills
            await self._register_skills()
            
            self.set_status(AgentStatus.IDLE)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize DevOps agent: {e}")
            return False
    
    async def shutdown(self) -> bool:
        """Shutdown the DevOps agent"""
        try:
            self.set_status(AgentStatus.OFFLINE)
            return True
        except Exception as e:
            self.logger.error(f"Error shutting down DevOps agent: {e}")
            return False
    
    async def execute_skill(self, skill_name: str, parameters: Dict[str, Any]) -> AgentResponse:
        """Execute a specific skill"""
        start_time = time.time()
        
        try:
            if skill_name == "generate_helm_chart":
                return await self._generate_helm_chart(parameters)
            elif skill_name == "validate_k8s_config":
                return await self._validate_k8s_config(parameters)
            elif skill_name == "get_k8s_resource_info":
                return await self._get_k8s_resource_info(parameters)
            elif skill_name == "suggest_k8s_optimization":
                return await self._suggest_k8s_optimization(parameters)
            else:
                return AgentResponse(
                    success=False,
                    message=f"Unknown skill: {skill_name}",
                    error="Skill not found"
                )
                
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Error executing skill {skill_name}",
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _register_skills(self):
        """Register agent skills"""
        skills = [
            AgentSkill(
                name="generate_helm_chart",
                description="Generate Helm chart based on application requirements and internal K8S configuration",
                category="helm",
                parameters={
                    "app_name": "string (required) - Application name",
                    "app_version": "string (required) - Application version",
                    "service_type": "string - Service type (ClusterIP, NodePort, LoadBalancer)",
                    "replicas": "integer - Number of replicas",
                    "container_image": "string (required) - Container image",
                    "container_port": "integer - Container port",
                    "resources": "object - Resource requests and limits",
                    "environment": "string - Deployment environment (dev, staging, prod)"
                },
                examples=[
                    "Generate a Helm chart for web application with 3 replicas",
                    "Create Helm chart for microservice with LoadBalancer service"
                ]
            ),
            AgentSkill(
                name="validate_k8s_config",
                description="Validate Kubernetes configuration against best practices and internal standards",
                category="k8s",
                parameters={
                    "config_content": "string (required) - K8S configuration YAML",
                    "resource_type": "string - Type of K8S resource (Deployment, Service, etc.)"
                },
                examples=[
                    "Validate this deployment configuration",
                    "Check if this service configuration follows our standards"
                ]
            ),
            AgentSkill(
                name="get_k8s_resource_info",
                description="Get information about K8S resources and best practices",
                category="k8s",
                parameters={
                    "resource_type": "string (required) - K8S resource type",
                    "query": "string - Specific information needed"
                },
                examples=[
                    "Tell me about Deployment resource specifications",
                    "What are the best practices for Service configuration?"
                ]
            ),
            AgentSkill(
                name="suggest_k8s_optimization",
                description="Suggest optimizations for K8S configurations",
                category="optimization",
                parameters={
                    "config_content": "string (required) - Current K8S configuration",
                    "optimization_type": "string - Type of optimization (performance, security, cost)"
                },
                examples=[
                    "Optimize this deployment for performance",
                    "Suggest security improvements for this configuration"
                ]
            )
        ]
        
        for skill in skills:
            await self.register_skill(skill)
    
    async def _load_k8s_knowledge(self):
        """Load internal K8S knowledge base"""
        knowledge_path = Path(self.settings.internal_k8s_knowledge_base)
        
        # Default knowledge base if files don't exist
        self.k8s_knowledge_base = {
            "deployment": {
                "best_practices": [
                    "Always set resource requests and limits",
                    "Use liveness and readiness probes",
                    "Implement proper image pull policies",
                    "Use labels and selectors effectively",
                    "Set appropriate replica counts"
                ],
                "common_patterns": {
                    "web_app": {
                        "replicas": 3,
                        "resources": {
                            "requests": {"cpu": "100m", "memory": "128Mi"},
                            "limits": {"cpu": "500m", "memory": "512Mi"}
                        },
                        "probes": {
                            "liveness": {"path": "/health", "initialDelaySeconds": 30},
                            "readiness": {"path": "/ready", "initialDelaySeconds": 5}
                        }
                    },
                    "microservice": {
                        "replicas": 2,
                        "resources": {
                            "requests": {"cpu": "50m", "memory": "64Mi"},
                            "limits": {"cpu": "200m", "memory": "256Mi"}
                        }
                    }
                }
            },
            "service": {
                "best_practices": [
                    "Use appropriate service types",
                    "Implement proper port naming",
                    "Set meaningful selectors",
                    "Consider service mesh integration"
                ],
                "types": {
                    "ClusterIP": "Internal service access within cluster",
                    "NodePort": "External access via node port",
                    "LoadBalancer": "External access via cloud load balancer"
                }
            },
            "helm": {
                "structure": {
                    "Chart.yaml": "Chart metadata",
                    "values.yaml": "Default configuration values",
                    "templates/": "K8S manifest templates",
                    "templates/deployment.yaml": "Deployment template",
                    "templates/service.yaml": "Service template",
                    "templates/ingress.yaml": "Ingress template (optional)",
                    "templates/configmap.yaml": "ConfigMap template (optional)",
                    "templates/secret.yaml": "Secret template (optional)"
                },
                "best_practices": [
                    "Use meaningful chart names and versions",
                    "Implement proper value validation",
                    "Use helper functions in templates",
                    "Include documentation and examples",
                    "Implement upgrade strategies"
                ]
            }
        }
        
        # Try to load from files if they exist
        if knowledge_path.exists():
            try:
                for file_path in knowledge_path.glob("*.json"):
                    with open(file_path, 'r') as f:
                        self.k8s_knowledge_base[file_path.stem] = json.load(f)
            except Exception as e:
                self.logger.warning(f"Could not load knowledge base files: {e}")
    
    async def _load_helm_templates(self):
        """Load Helm chart templates"""
        self.helm_templates = {
            "Chart.yaml": """apiVersion: v2
name: {{ .Chart.Name }}
description: A Helm chart for {{ .Values.app.name }}
type: application
version: {{ .Chart.Version }}
appVersion: "{{ .Values.app.version }}"
""",
            "values.yaml": """# Default values for {{ .Chart.Name }}
app:
  name: {{ .Chart.Name }}
  version: "1.0.0"
  environment: "development"

replicaCount: 1

image:
  repository: nginx
  pullPolicy: IfNotPresent
  tag: "latest"

service:
  type: ClusterIP
  port: 80
  targetPort: 80

ingress:
  enabled: false
  className: ""
  annotations: {}
  hosts:
    - host: chart-example.local
      paths:
        - path: /
          pathType: Prefix

resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 100m
    memory: 128Mi

autoscaling:
  enabled: false
  minReplicas: 1
  maxReplicas: 100
  targetCPUUtilizationPercentage: 80

nodeSelector: {}
tolerations: []
affinity: {}
""",
            "templates/deployment.yaml": """apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "{{ .Chart.Name }}.fullname" . }}
  labels:
    {{- include "{{ .Chart.Name }}.labels" . | nindent 4 }}
spec:
  {{- if not .Values.autoscaling.enabled }}
  replicas: {{ .Values.replicaCount }}
  {{- end }}
  selector:
    matchLabels:
      {{- include "{{ .Chart.Name }}.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      {{- with .Values.podAnnotations }}
      annotations:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      labels:
        {{- include "{{ .Chart.Name }}.selectorLabels" . | nindent 8 }}
    spec:
      {{- with .Values.imagePullSecrets }}
      imagePullSecrets:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      serviceAccountName: {{ include "{{ .Chart.Name }}.serviceAccountName" . }}
      securityContext:
        {{- toYaml .Values.podSecurityContext | nindent 8 }}
      containers:
        - name: {{ .Chart.Name }}
          securityContext:
            {{- toYaml .Values.securityContext | nindent 12 }}
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          ports:
            - name: http
              containerPort: {{ .Values.service.targetPort }}
              protocol: TCP
          livenessProbe:
            httpGet:
              path: /
              port: http
            initialDelaySeconds: 30
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /
              port: http
            initialDelaySeconds: 5
            periodSeconds: 5
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
      {{- with .Values.nodeSelector }}
      nodeSelector:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      {{- with .Values.affinity }}
      affinity:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      {{- with .Values.tolerations }}
      tolerations:
        {{- toYaml . | nindent 8 }}
      {{- end }}
""",
            "templates/service.yaml": """apiVersion: v1
kind: Service
metadata:
  name: {{ include "{{ .Chart.Name }}.fullname" . }}
  labels:
    {{- include "{{ .Chart.Name }}.labels" . | nindent 4 }}
spec:
  type: {{ .Values.service.type }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: {{ .Values.service.targetPort }}
      protocol: TCP
      name: http
  selector:
    {{- include "{{ .Chart.Name }}.selectorLabels" . | nindent 4 }}
""",
            "templates/_helpers.tpl": """{{/*
Expand the name of the chart.
*/}}
{{- define "{{ .Chart.Name }}.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "{{ .Chart.Name }}.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "{{ .Chart.Name }}.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "{{ .Chart.Name }}.labels" -}}
helm.sh/chart: {{ include "{{ .Chart.Name }}.chart" . }}
{{ include "{{ .Chart.Name }}.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "{{ .Chart.Name }}.selectorLabels" -}}
app.kubernetes.io/name: {{ include "{{ .Chart.Name }}.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "{{ .Chart.Name }}.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "{{ .Chart.Name }}.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}
"""
        }
    
    async def _generate_helm_chart(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Generate Helm chart based on parameters"""
        try:
            required_params = ["app_name", "app_version", "container_image"]
            for param in required_params:
                if param not in parameters:
                    return AgentResponse(
                        success=False,
                        message=f"Missing required parameter: {param}",
                        error="Missing required parameter"
                    )
            
            app_name = parameters["app_name"]
            app_version = parameters["app_version"]
            container_image = parameters["container_image"]
            
            # Generate chart files
            chart_files = {}
            
            # Chart.yaml
            chart_yaml = f"""apiVersion: v2
name: {app_name}
description: A Helm chart for {app_name}
type: application
version: 0.1.0
appVersion: "{app_version}"
"""
            chart_files["Chart.yaml"] = chart_yaml
            
            # Values.yaml with customizations
            values_content = self.helm_templates["values.yaml"]
            values_content = values_content.replace("{{ .Chart.Name }}", app_name)
            values_content = values_content.replace("nginx", container_image.split(":")[0])
            
            # Apply custom parameters
            if "replicas" in parameters:
                values_content = values_content.replace("replicaCount: 1", f"replicaCount: {parameters['replicas']}")
            
            if "service_type" in parameters:
                values_content = values_content.replace("type: ClusterIP", f"type: {parameters['service_type']}")
            
            if "container_port" in parameters:
                values_content = values_content.replace("port: 80", f"port: {parameters['container_port']}")
                values_content = values_content.replace("targetPort: 80", f"targetPort: {parameters['container_port']}")
            
            if "resources" in parameters:
                resources = parameters["resources"]
                if "requests" in resources:
                    cpu_req = resources["requests"].get("cpu", "100m")
                    memory_req = resources["requests"].get("memory", "128Mi")
                    values_content = values_content.replace("cpu: 100m", f"cpu: {cpu_req}")
                    values_content = values_content.replace("memory: 128Mi", f"memory: {memory_req}")
                
                if "limits" in resources:
                    cpu_lim = resources["limits"].get("cpu", "500m")
                    memory_lim = resources["limits"].get("memory", "512Mi")
                    values_content = values_content.replace("cpu: 500m", f"cpu: {cpu_lim}")
                    values_content = values_content.replace("memory: 512Mi", f"memory: {memory_lim}")
            
            chart_files["values.yaml"] = values_content
            
            # Template files
            template_files = ["deployment.yaml", "service.yaml", "_helpers.tpl"]
            for template_file in template_files:
                content = self.helm_templates[f"templates/{template_file}"]
                content = content.replace("{{ .Chart.Name }}", app_name)
                chart_files[f"templates/{template_file}"] = content
            
            return AgentResponse(
                success=True,
                message=f"Successfully generated Helm chart for {app_name}",
                data={
                    "chart_name": app_name,
                    "files": chart_files,
                    "next_steps": [
                        "1. Create a directory for your chart",
                        "2. Save the files in the appropriate locations",
                        "3. Customize values.yaml as needed",
                        "4. Test with: helm install <release-name> ./<chart-name>",
                        "5. Validate deployment with: helm test <release-name>"
                    ]
                }
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to generate Helm chart",
                error=str(e)
            )
    
    async def _validate_k8s_config(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Validate K8S configuration"""
        try:
            config_content = parameters.get("config_content", "")
            resource_type = parameters.get("resource_type", "")
            
            validation_results = {
                "valid": True,
                "warnings": [],
                "errors": [],
                "suggestions": []
            }
            
            # Parse YAML
            try:
                config = yaml.safe_load(config_content)
            except yaml.YAMLError as e:
                validation_results["valid"] = False
                validation_results["errors"].append(f"Invalid YAML: {e}")
                return AgentResponse(
                    success=True,
                    message="Configuration validation completed",
                    data=validation_results
                )
            
            # Basic validations based on resource type
            if resource_type.lower() == "deployment":
                validation_results.update(await self._validate_deployment(config))
            elif resource_type.lower() == "service":
                validation_results.update(await self._validate_service(config))
            
            return AgentResponse(
                success=True,
                message="Configuration validation completed",
                data=validation_results
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to validate configuration",
                error=str(e)
            )
    
    async def _validate_deployment(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate Deployment configuration"""
        results = {"valid": True, "warnings": [], "errors": [], "suggestions": []}
        
        spec = config.get("spec", {})
        template = spec.get("template", {})
        pod_spec = template.get("spec", {})
        
        # Check for resource requests/limits
        containers = pod_spec.get("containers", [])
        for i, container in enumerate(containers):
            if "resources" not in container:
                results["warnings"].append(f"Container {i} missing resource configuration")
                results["suggestions"].append("Add resource requests and limits for better resource management")
            else:
                resources = container["resources"]
                if "requests" not in resources:
                    results["warnings"].append(f"Container {i} missing resource requests")
                if "limits" not in resources:
                    results["warnings"].append(f"Container {i} missing resource limits")
        
        # Check for probes
        for i, container in enumerate(containers):
            if "livenessProbe" not in container:
                results["suggestions"].append(f"Consider adding liveness probe to container {i}")
            if "readinessProbe" not in container:
                results["suggestions"].append(f"Consider adding readiness probe to container {i}")
        
        # Check replicas
        if spec.get("replicas", 1) < 1:
            results["errors"].append("Replica count must be at least 1")
            results["valid"] = False
        
        return results
    
    async def _validate_service(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate Service configuration"""
        results = {"valid": True, "warnings": [], "errors": [], "suggestions": []}
        
        spec = config.get("spec", {})
        
        # Check service type
        service_type = spec.get("type", "ClusterIP")
        if service_type not in ["ClusterIP", "NodePort", "LoadBalancer"]:
            results["errors"].append(f"Invalid service type: {service_type}")
            results["valid"] = False
        
        # Check ports
        ports = spec.get("ports", [])
        if not ports:
            results["errors"].append("Service must have at least one port")
            results["valid"] = False
        
        # Check selector
        selector = spec.get("selector", {})
        if not selector:
            results["errors"].append("Service must have a selector")
            results["valid"] = False
        
        return results
    
    async def _get_k8s_resource_info(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Get information about K8S resources"""
        try:
            resource_type = parameters.get("resource_type", "").lower()
            query = parameters.get("query", "")
            
            if resource_type in self.k8s_knowledge_base:
                info = self.k8s_knowledge_base[resource_type]
                
                # Filter based on query if provided
                if query:
                    query_lower = query.lower()
                    filtered_info = {}
                    for key, value in info.items():
                        if query_lower in key.lower() or (isinstance(value, str) and query_lower in value.lower()):
                            filtered_info[key] = value
                    info = filtered_info if filtered_info else {"message": f"No specific information found for query: {query}"}
                
                return AgentResponse(
                    success=True,
                    message=f"Information about {resource_type}",
                    data=info
                )
            else:
                return AgentResponse(
                    success=False,
                    message=f"Unknown resource type: {resource_type}",
                    error="Resource type not found in knowledge base"
                )
                
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to get resource information",
                error=str(e)
            )
    
    async def _suggest_k8s_optimization(self, parameters: Dict[str, Any]) -> AgentResponse:
        """Suggest optimizations for K8S configurations"""
        try:
            config_content = parameters.get("config_content", "")
            optimization_type = parameters.get("optimization_type", "general")
            
            suggestions = []
            
            # Parse configuration
            try:
                config = yaml.safe_load(config_content)
            except yaml.YAMLError:
                return AgentResponse(
                    success=False,
                    message="Invalid YAML configuration",
                    error="Could not parse configuration"
                )
            
            # Analyze and suggest optimizations
            if optimization_type in ["performance", "general"]:
                suggestions.extend(await self._suggest_performance_optimizations(config))
            
            if optimization_type in ["security", "general"]:
                suggestions.extend(await self._suggest_security_optimizations(config))
            
            if optimization_type in ["cost", "general"]:
                suggestions.extend(await self._suggest_cost_optimizations(config))
            
            return AgentResponse(
                success=True,
                message="Optimization suggestions generated",
                data={
                    "optimization_type": optimization_type,
                    "suggestions": suggestions,
                    "priority": "high" if len(suggestions) > 5 else "medium"
                }
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message="Failed to generate optimization suggestions",
                error=str(e)
            )
    
    async def _suggest_performance_optimizations(self, config: Dict[str, Any]) -> List[str]:
        """Suggest performance optimizations"""
        suggestions = []
        
        if config.get("kind") == "Deployment":
            spec = config.get("spec", {})
            template = spec.get("template", {})
            pod_spec = template.get("spec", {})
            containers = pod_spec.get("containers", [])
            
            for container in containers:
                # Check resource limits
                resources = container.get("resources", {})
                if not resources.get("limits"):
                    suggestions.append("Set resource limits to prevent resource starvation")
                
                # Check for proper CPU/Memory settings
                if resources:
                    requests = resources.get("requests", {})
                    limits = resources.get("limits", {})
                    
                    cpu_req = requests.get("cpu", "0")
                    cpu_lim = limits.get("cpu", "0")
                    
                    if cpu_req and cpu_lim and cpu_req == cpu_lim:
                        suggestions.append("Consider setting CPU limits higher than requests for burst capacity")
        
        return suggestions
    
    async def _suggest_security_optimizations(self, config: Dict[str, Any]) -> List[str]:
        """Suggest security optimizations"""
        suggestions = []
        
        if config.get("kind") == "Deployment":
            spec = config.get("spec", {})
            template = spec.get("template", {})
            pod_spec = template.get("spec", {})
            
            # Check security context
            if "securityContext" not in pod_spec:
                suggestions.append("Add pod security context for better security")
            
            containers = pod_spec.get("containers", [])
            for container in containers:
                if "securityContext" not in container:
                    suggestions.append("Add container security context")
            
            # Check for privileged containers
            for container in containers:
                security_context = container.get("securityContext", {})
                if security_context.get("privileged", False):
                    suggestions.append("Avoid running containers as privileged")
        
        return suggestions
    
    async def _suggest_cost_optimizations(self, config: Dict[str, Any]) -> List[str]:
        """Suggest cost optimizations"""
        suggestions = []
        
        if config.get("kind") == "Deployment":
            spec = config.get("spec", {})
            replicas = spec.get("replicas", 1)
            
            if replicas > 3:
                suggestions.append("Consider using horizontal pod autoscaling instead of high replica counts")
            
            # Check for over-provisioned resources
            template = spec.get("template", {})
            pod_spec = template.get("spec", {})
            containers = pod_spec.get("containers", [])
            
            for container in containers:
                resources = container.get("resources", {})
                limits = resources.get("limits", {})
                
                if limits:
                    memory_limit = limits.get("memory", "")
                    if memory_limit and "Gi" in memory_limit:
                        suggestions.append("Review memory limits - consider if high memory allocation is necessary")
        
        return suggestions
