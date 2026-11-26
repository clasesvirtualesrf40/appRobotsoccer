import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Robots Factory 4.0 — Control BLE",
    page_icon="🤖",
    layout="centered",
)

html_code = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no" />
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      background: #111827;
      color: #f9fafb;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      margin: 0;
      padding: 16px;
      gap: 18px;
      touch-action: manipulation;
    }
    .panel {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      width: 100%;
      max-width: 380px;
    }
    button {
      border: none;
      border-radius: 14px;
      font-size: 1.05rem;
      font-weight: 700;
      cursor: pointer;
      user-select: none;
      -webkit-user-select: none;
    }
    #btnConectar {
      background: #2563eb;
      color: white;
      padding: 14px 20px;
      width: 100%;
    }
    #btnDesconectar {
      background: #374151;
      color: white;
      padding: 10px 18px;
      width: 100%;
    }
    .estado {
      font-size: 0.95rem;
      color: #93c5fd;
      text-align: center;
    }
    .pad {
      display: grid;
      grid-template-columns: repeat(3, 88px);
      grid-template-rows: repeat(3, 88px);
      gap: 12px;
      margin-top: 6px;
    }
    .ctrl {
      background: #1f2937;
      color: #fff;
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
    .empty { visibility: hidden; }
  </style>
</head>
<body>
  <div class="panel">
    <h2 style="margin:0;">Robots Factory 4.0</h2>
    <div id="estado" class="estado">Desconectado</div>
    <button id="btnConectar">Buscar y conectar robot</button>
    <button id="btnDesconectar" disabled>Desconectar</button>
  </div>

  <div class="pad">
    <div class="empty"></div>
    <button class="ctrl" data-cmd="2">▲</button>
    <div class="empty"></div>

    <button class="ctrl" data-cmd="4">◀</button>
    <button class="ctrl stop" data-cmd="5">■</button>
    <button class="ctrl" data-cmd="6">▶</button>

    <div class="empty"></div>
    <button class="ctrl" data-cmd="8">▼</button>
    <div class="empty"></div>
  </div>

  <script>
    const SERVICE_UUID = "6e400001-b5a3-f393-e0a9-e50e24dcca9e";
    const RX_CHAR_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e";

    let device = null;
    let rxChar = null;

    const estadoEl = document.getElementById("estado");
    const btnConectar = document.getElementById("btnConectar");
    const btnDesconectar = document.getElementById("btnDesconectar");

    function setEstado(msg) {
      estadoEl.textContent = msg;
    }

    async function enviarComando(cmd) {
      if (!rxChar) return;
      try {
        const data = new TextEncoder().encode(cmd);
        if (rxChar.writeValueWithoutResponse) {
          await rxChar.writeValueWithoutResponse(data);
        } else {
          await rxChar.writeValue(data);
        }
      } catch (err) {
        console.error(err);
      }
    }

    btnConectar.addEventListener("click", async () => {
      if (!navigator.bluetooth) {
        setEstado("Navegador sin Web Bluetooth. Usa Chrome/Edge en PC o Bluefy en iOS.");
        return;
      }
      try {
        setEstado("Buscando robots BLE...");
        device = await navigator.bluetooth.requestDevice({
          filters: [{ services: [SERVICE_UUID] }],
          optionalServices: [SERVICE_UUID]
        });

        device.addEventListener("gattserverdisconnected", () => {
          rxChar = null;
          btnDesconectar.disabled = true;
          setEstado("Robot desconectado");
        });

        setEstado(`Conectando a ${device.name || "Robot"}...`);
        const server = await device.gatt.connect();
        const service = await server.getPrimaryService(SERVICE_UUID);
        rxChar = await service.getCharacteristic(RX_CHAR_UUID);

        btnDesconectar.disabled = false;
        setEstado(`Conectado a: ${device.name || "Robots Factory"}`);
      } catch (err) {
        setEstado("Conexión cancelada o no disponible.");
      }
    });

    btnDesconectar.addEventListener("click", async () => {
      await enviarComando("5");
      if (device && device.gatt.connected) {
        device.gatt.disconnect();
      }
    });

    document.querySelectorAll(".ctrl").forEach((btn) => {
      const cmd = btn.dataset.cmd;
      btn.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        enviarComando(cmd);
      });
      const stopMove = (e) => {
        e.preventDefault();
        if (cmd !== "5") enviarComando("5");
      };
      btn.addEventListener("pointerup", stopMove);
      btn.addEventListener("pointerleave", stopMove);
      btn.addEventListener("pointercancel", stopMove);
    });
  </script>
</body>
</html>
"""

components.html(html_code, height=560)
