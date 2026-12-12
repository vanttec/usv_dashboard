# USV telemetry stack

This repository is the land workstation stack: it runs InfluxDB, Grafana, and
`usv_receiver.py`. A Holybro radio connected to the workstation receives the
Jetson's serial telemetry. The receiver decodes the binary `0xFE` / `0xFD`
packets from the `vanttec_usv` SiK bridge and writes supported telemetry
fields to local InfluxDB for the **USV Telemetry** dashboard. It supports the
`develop` topic layout and the `feature/HAL_CAN` telemetry layout.
`dummy_receiver.py` remains available for manual testing and is not run by
Compose.

Set `RADIO_DEVICE` in `.env` to the host radio device (usually `/dev/ttyUSB0`
or `/dev/ttyACM0`). Compose maps it into the receiver container as
`/dev/radio`. `RADIO_BAUD` defaults to 115200. The ground-side radio must be
connected before starting the Compose stack. `RADIO_PROTOCOL_PROFILE`
defaults to `auto`; set it to `develop` or `feature_hal_can` to select a
protocol layout explicitly.

## Run locally

1. Install Docker Engine and the Docker Compose plugin.
2. Copy `.env.example` to `.env` and replace the sample values with unique
   credentials for that computer. `.env` is ignored by Git; never commit or
   send it to teammates.
3. Start the stack: `docker compose up -d --build`.
4. Open Grafana at `http://localhost:3000` and sign in with
   `GRAFANA_ADMIN_USER` and `GRAFANA_ADMIN_PASSWORD` from `.env`.
   InfluxDB is available at `http://localhost:8086` with the InfluxDB
   credentials from `.env`.

Every teammate does these steps separately. The default bind address is
localhost, so the services are available only on that person's computer.
InfluxDB and Grafana data persist in Docker volumes across container restarts.
`docker compose down` preserves data; `docker compose down -v` deletes it.

## Included dashboard and data

Grafana provisions `grafana/dashboards/usv-telemetry-v2.json` directly as a
`dashboard.grafana.app/v2` resource. Its panels, layout, variables, and queries
remain in the v2 model. Its exported datasource reference is mapped to the
local InfluxDB datasource, and the Flux queries use that datasource's default
bucket.

The Grafana data source, InfluxDB initialization, and receiver all use the
org, bucket, and token settings from `.env`. Received telemetry is written to
the `usv_data` measurement with tag `vessel=usv_1`. The receiver auto-detects
the known packet layouts from their message IDs and field counts. The
`develop` layout sends pose, velocity, location, operating mode, and objects;
the `feature/HAL_CAN` layout sends STM32 heartbeat, operating mode, battery
voltage, armed state, auxiliary selector, pose, and velocity. The receiver
stores the dashboard fields, decodes object packets without storing them, and
records the HAL-CAN heartbeat as an integer millisecond uptime. That heartbeat
is the STM32 uptime counter, not a liveness boolean.

## Credentials

`.env.example` documents the required settings. Use different long passwords
for InfluxDB and Grafana, plus a unique random InfluxDB token. Each teammate
should use their own local values. The InfluxDB token is an administrator
token for that local instance and is passed to the local Grafana data source
and radio receiver; do not reuse it for a shared or internet-facing service.

The Compose configuration requires these values and does not contain usable
passwords or tokens. The checked-in `.env.example` contains placeholders only.
