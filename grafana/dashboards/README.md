`usv-telemetry-v2.json` is the Grafana `dashboard.grafana.app/v2` resource from
the updated ROS-topic dashboard. It stays in the v2 schema and is loaded through
Grafana 13.3 file provisioning. Its exported datasource is bound to the local
`usv-influxdb` datasource and queries use that datasource's default bucket.
