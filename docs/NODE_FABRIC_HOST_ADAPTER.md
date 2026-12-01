# LinuxKoronos trusted-node service (host adapter)

LinuxKoronos is a Linux-hosted Koronos runtime. Its node-fabric service uses the host Linux TCP/IP stack, TLS implementation, filesystem and process model. It does not provide a native Koronos NIC driver or a freestanding Koronos network stack.

The shared p2p/python/node_fabric_service.py implementation is included in the LinuxKoronos package under share/chimera/p2p/python/. It supports the same HTTPS/mutual-TLS peer protocol, explicit node approval, independent model-exchange consent, node-map JSON and bounded federated knowledge records as ChimeraIIOS and OctavianOS.

After extracting the package to /usr/local, configure /etc/chimera/node-fabric.env from packaging/systemd/node-fabric.env.example, install the service unit and enable it:

```bash
sudo groupadd --system chimera || true
sudo useradd --system --gid chimera --home-dir /var/lib/chimera --no-create-home --shell /usr/sbin/nologin chimera || true
sudo install -d -o root -g chimera -m 0750 /etc/chimera
sudo install -o root -g chimera -m 0640 /usr/local/share/chimera/packaging/systemd/node-fabric.env.example /etc/chimera/node-fabric.env
sudo install -m 0644 /usr/local/share/chimera/packaging/systemd/chimera-node-fabric.service /etc/systemd/system/chimera-node-fabric.service
sudo systemctl daemon-reload
sudo systemctl enable --now chimera-node-fabric.service
```

Create the chimera system account and PKI files before enabling the service. Never use the placeholder certificate fingerprint. Set CHIMERA_NODE_FABRIC_ORIGIN to the exact desktop origin (no wildcard CORS), and ensure the local TLS certificate includes 127.0.0.1 in its subject alternative names. Keep port 9443 restricted to approved local/VPN/Internet peers.

Node state and accepted model-information JSON are stored under /var/lib/chimera. Only research records, model metadata, embedding metadata, telemetry summaries and evaluation summaries are accepted. Executable code, drivers, scripts, credentials and raw model weights are rejected.

A successful hosted service test is not evidence of native Koronos NIC support. Linux remains responsible for the physical NIC and network stack in this edition.
