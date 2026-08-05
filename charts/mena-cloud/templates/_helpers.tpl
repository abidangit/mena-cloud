{{/* Common helpers for chart names */}}
{{- define "mena-cloud.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "mena-cloud.fullname" -}}
{{- printf "%s" (include "mena-cloud.name" .) -}}
{{- end -}}
