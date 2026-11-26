import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Robots Factory 4.0",
    page_icon="🤖",
    layout="centered",
)

st.markdown("### Robots Factory 4.0 — Control BLE")
st.caption("Usa Chrome/Edge en Windows o el navegador Bluefy en iPhone/iPad.")

html_code = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no" />
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
      background: #0f172a;
      color: #f8fafc;
      margin: 0;
      padding: 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 16px;
      touch-action: manipulation;
    }
    .box {
      width: 100%;
      max-width: 380px;
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 16px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .status {
      font-size: 0.95rem;
      color: #93c5fd;
      text-align: center;
      min-height: 22px;
    }
    button {
      border: none;
      border-radius: 12px;
      font-weight: 700;
      cursor: pointer;
      user-select: none;
      -webkit-user-select: none;
    }
    .btn-connect {
      background: #2563eb;
      color: #ffffff;
      padding: 13px 16px;
      font-size: 1rem;
      width: 100%;
    }
    .btn-disconnect {
      background: #475569;
      color: #ffffff;
      padding: 10px 14px;
      font-size: 0.95rem;
      width: 100%;
    }
    .btn-disconnect:disabled {
      opacity: 0.45;
      cursor: not-allowed;
    }
    .pad {
      display: grid;
      grid-template-columns: repeat(3, 88px);
      grid-template-rows: repeat(3, 88px);
      gap: 12px;
      margin-top: 4px;
    }
    .ctrl {
      background: #1e293b;
      color: #ffffff;
      border: 2px solid #3b82f6;
      font-size: 1.6rem;
    }
    .ctrl:active {
      background: #2563eb;
      transform: scale(0.96);
    }
    .stop {
      background: #dc2626;
      border-color: #ef4444;
    }
    .empty {
      visibility: hidden;
    }
    .cmd-info {
      font-size: 0.85rem;
      color: #cbd5e1;
      text-align: center;
    }
  </style>
</head>
<body>
  <div class="box">
    <div id="status" class="status">Listo para buscar robot</div>
    <button id="btnConnect" class="btn-connect">Buscar y conectar robot</button>
    <button id="btnDisconnect" class="btn-disconnect" disabled>Desconectar</button>
  </div>

  <div class="pad">
    <div class="empty"></div>
    <button class="ctrl" data-cmd="2" title="Adelante (2)">▲</button>
    <div class="empty"></div>

    <button class="ctrl" data-cmd="4" title="Izquierda (4)">◀</button>
    <button class="ctrl stop" data-cmd="5" title="Detener (5)">■</button>
    <button class="ctrl" data-cmd="6" title="Derecha (6)">▶</button>

    <div class="empty"></div>
    <button class="ctrl" data-cmd="8" title="Retroceder (8)">▼</button>
    <div class="empty"></div>
  </div>

  <div id="cmdInfo" class="cmd-info">Último comando: 5 (Detenido)</div>

  <script>
    const SERVICE_UUID = "6e400001-b5a3-f393-e0a9-e50e24dcca9e";
    const RX_CHAR_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e";

    let bleDevice = null;
    let rxCharacteristic = null;

    const statusEl = document.getElementById("status");
    const cmdInfoEl = document.getElementById("cmdInfo");
    const btnConnect = document.getElementById("btnConnect");
    const btnDisconnect = document.getElementById("btnDisconnect");

    function setStatus(msg) {
      statusEl.textContent = msg;
    }

    async function sendCommand(cmd) {
      cmdInfoEl.textContent = `Último comando: ${cmd}`;
      if (!rxCharacteristic) return;
      try {
        const payload = new TextEncoder().encode(cmd);
        if (rxCharacteristic.writeValueWithoutResponse) {
          await rxCharacteristic.writeValueWithoutResponse(payload);
        } else {
          await rxCharacteristic.writeValue(payload);
        }
      } catch (err) {
        console.error("Error BLE:", err);
      }
    }

    btnConnect.addEventListener("click", async () => {
      if (!navigator.bluetooth) {
        setStatus("Web Bluetooth no disponible aquí. Usa Chrome/Edge o Bluefy.");
        return;
      }

      try {
        setStatus("Buscando dispositivos BLE...");
        bleDevice = await navigator.bluetooth.requestDevice({
          filters: [{ services: [SERVICE_UUID] }],
          optionalServices: [SERVICE_UUID]
        });

        bleDevice.addEventListener("gattserverdisconnected", () => {
          rxCharacteristic = null;
          btnDisconnect.disabled = true;
          setStatus("Robot desconectado");
        });

        setStatus(`Conectando a ${bleDevice.name || "Robot"}...`);
        const server = await bleDevice.gatt.connect();
        const service = await server.getPrimaryService(SERVICE_UUID);
        rxCharacteristic = await service.getCharacteristic(RX_CHAR_UUID);

        btnDisconnect.disabled = false;
        setStatus(`Conectado: ${bleDevice.name || "Robots Factory"}`);
      } catch (err) {
        setStatus("Conexión cancelada o no encontrada.");
      }
    });

    btnDisconnect.addEventListener("click", async () => {
      await sendCommand("5");
      if (bleDevice && bleDevice.gatt && bleDevice.gatt.connected) {
        bleDevice.gatt.disconnect();
      }
    });

    document.querySelectorAll(".ctrl").forEach((btn) => {
      const cmd = btn.dataset.cmd;

      btn.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        sendCommand(cmd);
      });

      const stopOnRelease = (e) => {
        e.preventDefault();
        if (cmd !== "5") {
          sendCommand("5");
        }
      };

      btn.addEventListener("pointerup", stopOnRelease);
      btn.addEventListener("pointerleave", stopOnRelease);
      btn.addEventListener("pointercancel", stopOnRelease);
    });
  </script>
</body>
</html>
"""

components.html(html_code, height=580)
