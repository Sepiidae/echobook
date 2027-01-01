{{- define "echobook.fullname" -}}{{ .Release.Name | trunc 50 | trimSuffix "-" }}{{- end -}}
{{- define "echobook.labels" -}}
app.kubernetes.io/part-of: echobook
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
{{- end -}}
{{- define "echobook.serverImage" -}}{{ .Values.server.image.repository }}:{{ .Values.server.image.tag | default .Chart.AppVersion }}{{- end -}}
{{- define "echobook.webImage" -}}{{ .Values.web.image.repository }}:{{ .Values.web.image.tag | default .Chart.AppVersion }}{{- end -}}
{{- define "echobook.serverEnv" -}}
- name: ECHOBOOK_DATA_DIR
  value: /data
{{- if .Values.database.existingSecret }}
- name: ECHOBOOK_DATABASE_URL
  valueFrom: { secretKeyRef: { name: {{ .Values.database.existingSecret }}, key: ECHOBOOK_DATABASE_URL } }
{{- else if .Values.database.url }}
- name: ECHOBOOK_DATABASE_URL
  value: {{ .Values.database.url | quote }}
{{- end }}
- name: ECHOBOOK_SQLITE_JOURNAL_MODE
  value: {{ .Values.server.sqliteJournalMode | default "delete" | quote }}
- name: ECHOBOOK_SECRET_KEY
  valueFrom: { secretKeyRef: { name: {{ .Values.secretKey.existingSecret | default (printf "%s-secret" (include "echobook.fullname" .)) }}, key: ECHOBOOK_SECRET_KEY } }
{{- range $k, $v := .Values.server.env }}
- name: {{ $k }}
  value: {{ $v | quote }}
{{- end }}
{{- end -}}
