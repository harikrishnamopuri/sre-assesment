{{- define "fluent-bit.fullname" -}}
{{- if .Values.serviceAccount.name -}}
{{ .Values.serviceAccount.name -}}
{{- else -}}
{{ printf "%s-fluent-bit" .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}
