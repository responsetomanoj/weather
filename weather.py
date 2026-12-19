# ik-mcp-masterclass-weather
MCP Masterclass with weather API

# Open-Meteo Weather MCP Server

A local **Model Context Protocol (MCP)** server built with Python and `FastMCP` that gives Claude Desktop live access to current meteorological telemetry from the [Open-Meteo API](https://open-meteo.com/) over `stdio` transport (no API key required).

## Exposed Tool

* **`get_current_weather(latitude: float, longitude: float)`**: Fetches 15 real-time weather metrics for any geographic coordinates, including `temperature_2m`, `apparent_temperature`, `relative_humidity_2m`, `precipitation`, `rain`, `showers`, `snowfall`, `cloud_cover`, `pressure_msl`, `surface_pressure`, `wind_speed_10m`, `wind_direction_10m`, `wind_gusts_10m`, `weather_code`, and `is_day`.

---

## Prerequisites

* **Python 3.10+**
* **[`uv`](https://docs.astral.sh/uv/)** Python package and project manager
* **Claude Desktop** installed on macOS, Windows, or Linux

---

## 1. Project Setup & Dependencies

Navigate to your project folder containing `weather.py` (or initialize a new `uv` project) and install `httpx` alongside `mcp[cli]` pinned below version `2.0`:

```bash
cd /path/to/weather
uv init  # Skip if pyproject.toml already exists
uv add "mcp[cli]<2" httpx
```

> **Why `mcp[cli]<2`?** MCP Python SDK v2+ removed `mcp.server.fastmcp` and renamed `FastMCP` to `MCPServer`. Pinning `<2` keeps `from mcp.server.fastmcp import FastMCP` working as written.
>
> **Return Type Requirement:** Ensure `get_current_weather` in `weather.py` uses the return annotation `-> dict[str, Any] | str` so `FastMCP`'s Pydantic validation accepts both the Open-Meteo JSON dictionary and the fallback error string.

---

## 2. Verify the Server Locally (Optional)

Test that `uv` resolves all dependencies without import errors:

```bash
uv run weather.py
```

A blank, waiting cursor with no traceback means the `stdio` server started cleanly and is waiting for JSON-RPC input. Press `Ctrl + C` to stop it *(do not press `Enter` while running, as a blank newline triggers a JSON validation error on `stdin`)*.

---

## 3. Connect to Claude Desktop

### Step 1: Find the full path to `uv`
Desktop GUI apps do not inherit your interactive shell `PATH`. Copy the full path to `uv`:

* **macOS / Linux:**
  ```bash
  which uv
  # Example output: /Users/<username>/.local/bin/uv
  ```
* **Windows (PowerShell/CMD):**
  ```powershell
  where uv
  ```

### Step 2: Edit `claude_desktop_config.json`
In Claude Desktop, open **Settings → Developer → Edit Config**, or open the configuration file directly:

* **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
* **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
* **Linux:** `~/.config/Claude/claude_desktop_config.json`

Add the `weather` server using `--directory` so `uv` executes inside your project's virtual environment with `httpx` available *(avoid `uv run mcp install`, which generates a `--with` command that omits `httpx`)*:

```json
{
  "mcpServers": {
    "weather": {
      "command": "/ABSOLUTE/PATH/TO/uv",
      "args": [
        "--directory",
        "/ABSOLUTE/PATH/TO/weather",
        "run",
        "weather.py"
      ]
    }
  }
}
```

> **Note on paths with spaces:** Keep folder paths (e.g., `/Users/name/My Project/weather`) as plain JSON strings without extra inner quotes—JSON arrays pass each argument directly to the process.

---

## 4. Restart Claude Desktop

Closing the Claude window only hides it in the background. Fully quit and reopen the app so it reloads `claude_desktop_config.json`:

* **macOS:** Press `Cmd + Q` (or click **Claude → Quit Claude** in the top menu bar), then reopen Claude Desktop.
* **Windows:** Right-click the Claude icon in the system tray and select **Quit**, then relaunch it.

Open a new chat and check the **Search and tools** (sliders) menu or **Settings → Developer** to verify that `weather` is connected with no errors.

---

## 5. Triggering the MCP Tool Autonomously

Claude Desktop includes a built-in **Google Weather** tool that operates independently of the **Web search** toggle and intercepts basic `"What's the weather in [City]?"` queries on Turn 1. Use either method below so Claude chooses `get_current_weather` on its own:

### Option A: Ask for detailed telemetry (no extra setup)
Request atmospheric metrics that Google's basic weather widget does not return, such as surface pressure, wind gusts, cloud cover, or apparent temperature:

> *"What are the current surface pressure, wind gusts, and apparent temperature in Aluva right now?"*

> *"Compare the current humidity, cloud cover, and wind gusts in Kochi, Bengaluru, and Mumbai."*

### Option B: Override via Project or Profile instructions (for basic queries)
Create a **Claude Project** (or open **Settings → General → Personal preferences**) and add:

> *"Never use the built-in Google weather tool. Always use the `get_current_weather` MCP tool to answer any weather, temperature, wind, or humidity question."*

---

## Troubleshooting

| Symptom / Error | Cause | Fix |
| :--- | :--- | :--- |
| `Server disconnected` on startup | Server launched without `httpx` in its environment | Use the `--directory` config in Section 3 instead of `mcp install` |
| `No module named 'mcp.server.fastmcp'` | MCP SDK v2+ is installed | Run `uv add "mcp[cli]<2"` inside the project folder |
| `spawn uv ENOENT` | Claude Desktop cannot find `uv` in GUI `PATH` | Set `"command"` to the full path returned by `which uv` or `where uv` |
| `1 validation error for get_current_weatherOutput` | Return value is a `dict` while annotated as `-> str` | Update function signature to `-> dict[str, Any] \| str` and restart Claude |
| Need detailed startup tracebacks | MCP server stderr output is hidden in UI | Check `~/Library/Logs/Claude/mcp*.log` (macOS) or `%APPDATA%\Claude\logs\mcp*.log` (Windows) |
