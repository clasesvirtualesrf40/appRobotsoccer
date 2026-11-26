import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Robots Factory 4.0",
    page_icon="🤖",
    layout="centered",
)

st.markdown("### Robots Factory 4.0 — Control BLE")
st.caption("Táctil (iPad / iPhone / portátil táctil), ratón o teclado de laptop.")

html_code = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <style>
    * {
      box-sizing: border-box;
      -webkit-tap-highlight-color: transparent;
    }
    body {
      font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
      background: #0f172a;
      color: #f8fafc;
      margin: 0;
      padding: 14px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 14px;
      user-select: none;
      -webkit-user-select: none;
      -webkit-touch-callout: none;
    }
    .box {
      width: 100%;
      max-width: 390px;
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
      -webkit-touch-callout: none;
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
      grid-template-columns: repeat(3, 92px);
      grid-template-rows: repeat(3, 92px);
      gap: 12px;
      margin-top: 4px;
      touch-action: none;
    }
    .ctrl {
      background: #1e293b;
      color: #ffffff;
      border: 2px solid #3b82f6;
      font-size: 1.55rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 2px;
      touch-action: none;
    }
    .ctrl small {
      font-size: 0.7rem;
      font-weight: 600;
      color: #cbd5e1;
    }
    .ctrl.active,
    .ctrl:active {
      background: #2563eb;
      transform: scale(0.96);
    }
    .stop {
      background: #dc2626;
      border-color: #ef4444;
    }
    .stop.active,
    .stop:active {
      background: #b91c1c;
    }
    .empty {
      visibility: hidden;
    }
    .hint {
      font-size: 0.82rem;
      color: #cbd5e1;
      text-align: center;
      line-height: 1.4;
      max-width: 390px;
    }
  </style>
</head>
<body>
  <div class="box">
    <div id="status" class="status">Listo para buscar robot</div>
    <button id="btnConnect" class="btn-connect">Buscar y conectar robot</button>
    <button id="btnDisconnect" class="btn-disconnect" disabled>Desconectar</button>
  </div>

  <div class="pad" id="controlPad">
    <div class="empty"></div>
    <button class="ctrl" data-cmd="2" aria-label="Adelante">
      <span>▲</span>
      <small>↑ / 2 / W</small>
    </button>
    <div class="empty"></div>

    <button class="ctrl" data-cmd="4" aria-label="Izquierda">
      <span>◀</span>
      <small>← / 4 / A</small>
    </button>
    <button class="ctrl stop" data-cmd="5" aria-label="Detener">
      <span>■</span>
      <small>5 / Espacio</small>
    </button>
    <button class="ctrl" data-cmd="6" aria-label="Derecha">
      <span>▶</span>
      <small>→ / 6 / D</small>
    </button>

    <div class="empty"></div>
    <button class="ctrl" data-cmd="8" aria-label="Retroceder">
      <span>▼</span>
      <small>↓ / 8 / S</small>
    </button>
    <div class="empty"></div>
  </div>

  <div id="cmdInfo" class="hint">
    Último comando: 5 (Detenido)<br />
    Teclado: Flechas, WASD o 2/8/4/6 (suelta para frenar; 5 o Espacio detiene)
  </div>

  <script>
    const SERVICE_UUID = "6e400001-b5a3-f393-e0a9-e50e24dcca9e";
    const RX_CHAR_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e";

    let bleDevice = null;
    let rxCharacteristic = null;
    let lastSentCmd = "5";
    let activeKeyCmd = null;
    let isWriting = false;
    let pendingCmd = null;

    const statusEl = document.getElementById("status");
    const cmdInfoEl = document.getElementById("cmdInfo");
    const btnConnect = document.getElementById("btnConnect");
    const btnDisconnect = document.getElementById("btnDisconnect");
    const ctrlButtons = Array.from(document.querySelectorAll(".ctrl"));

    function setStatus(msg) {
      statusEl.textContent = msg;
    }

    function setButtonVisual(cmd, isActive) {
      ctrlButtons.forEach((btn) => {
        if (btn.dataset.cmd === cmd) {
          btn.classList.toggle("active", isActive);
        }
      });
    }

    function updateHint(cmd) {
      const labels = {
        "2": "2 (Adelante)",
        "8": "8 (Retroceder)",
        "4": "4 (Izquierda)",
        "6": "6 (Derecha)",
        "5": "5 (Detenido)"
      };
      cmdInfoEl.innerHTML =
        `Último comando: ${labels[cmd] || cmd}<br />` +
        `Teclado: Flechas, WASD o 2/8/4/6 (suelta para frenar; 5 o Espacio detiene)`;
    }

    function enqueueCommand(cmd, force = false) {
      if (!force && cmd === lastSentCmd && !pendingCmd) return;
      pendingCmd = cmd;
      lastSentCmd = cmd;
      updateHint(cmd);
      flushQueue();
    }

    function flushQueue() {
      if (isWriting || !pendingCmd) return;
      const cmdToSend = pendingCmd;
      pendingCmd = null;

      if (!rxCharacteristic) return;
      isWriting = true;

      const payload = new TextEncoder().encode(cmdToSend);
      const writePromise = rxCharacteristic.writeValueWithoutResponse
        ? rxCharacteristic.writeValueWithoutResponse(payload)
        : rxCharacteristic.writeValue(payload);

      writePromise
        .catch((err) => console.error("Error BLE:", err))
        .finally(() => {
          isWriting = false;
          if (pendingCmd) flushQueue();
        });
    }

    function stopRobot() {
      activeKeyCmd = null;
      ctrlButtons.forEach((b) => b.classList.remove("active"));
      enqueueCommand("5");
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
          lastSentCmd = "5";
          pendingCmd = null;
          isWriting = false;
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

    btnDisconnect.addEventListener("click", () => {
      enqueueCommand("5", true);
      if (bleDevice && bleDevice.gatt && bleDevice.gatt.connected) {
        bleDevice.gatt.disconnect();
      }
    });

    ctrlButtons.forEach((btn) => {
      const cmd = btn.dataset.cmd;

      btn.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        try {
          btn.setPointerCapture(e.pointerId);
        } catch (_) {}
        setButtonVisual(cmd, true);
        enqueueCommand(cmd);
      });

      const releasePointer = (e) => {
        e.preventDefault();
        setButtonVisual(cmd, false);
        if (cmd !== "5") {
          enqueueCommand("5");
        }
      };

      btn.addEventListener("pointerup", releasePointer);
      btn.addEventListener("pointercancel", releasePointer);
      btn.addEventListener("contextmenu", (e) => e.preventDefault());
    });

    function mapKeyToCommand(key) {
      const k = key.toLowerCase();
      if (key === "ArrowUp" || k === "w" || k === "2") return "2";
      if (key === "ArrowDown" || k === "s" || k === "8") return "8";
      if (key === "ArrowLeft" || k === "a" || k === "4") return "4";
      if (key === "ArrowRight" || k === "d" || k === "6") return "6";
      if (k === "5" || key === " " || key === "Escape") return "5";
      return null;
    }

    window.addEventListener("keydown", (e) => {
      const cmd = mapKeyToCommand(e.key);
      if (!cmd) return;

      if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(e.key)) {
        e.preventDefault();
      }
      if (e.repeat) return;

      if (cmd === "5") {
        stopRobot();
        setButtonVisual("5", true);
        setTimeout(() => setButtonVisual("5", false), 150);
        return;
      }

      if (activeKeyCmd && activeKeyCmd !== cmd) {
        setButtonVisual(activeKeyCmd, false);
      }
      activeKeyCmd = cmd;
      setButtonVisual(cmd, true);
      enqueueCommand(cmd);
    });

    window.addEventListener("keyup", (e) => {
      const cmd = mapKeyToCommand(e.key);
      if (!cmd || cmd === "5") return;

      setButtonVisual(cmd, false);
      if (activeKeyCmd === cmd) {
        stopRobot();
      }
    });

    window.addEventListener("blur", () => {
      stopRobot();
    });
  </script>
</body>
</html>
"""

components.html(html_code, height=640)
