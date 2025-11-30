# Troubleshooting Guide

This guide helps you resolve common issues with DroidFlow AI and its components (GELab-Zero, n8n integration, agentic AI).

## Device Connection Issues

### Device Not Found

**Symptoms:**
- `adb devices` shows no devices
- GELab-Zero returns "No devices available"

**Solutions:**

1. **Check USB connection:**
   ```bash
   # List USB devices
   lsusb  # Linux
   system_profiler SPUSBDataType  # macOS
   ```

2. **Restart ADB:**
   ```bash
   adb kill-server
   adb start-server
   adb devices
   ```

3. **Enable USB debugging:**
   - Settings → Developer options → USB debugging

4. **Authorize computer:**
   - Look for prompt on Android device
   - Tap "Always allow from this computer"

5. **Check ADB path:**
   ```bash
   which adb
   # Set in config or environment
   export ADB_PATH=/path/to/adb
   ```

### Device Shows "unauthorized"

**Solutions:**

1. Revoke USB debugging authorizations:
   - Settings → Developer options → Revoke USB debugging authorizations
   
2. Reconnect and re-authorize

3. Delete `~/.android/adbkey` and restart ADB

### Emulator Not Connecting

**Solutions:**

1. **Wait for boot:**
   ```bash
   adb wait-for-device
   ```

2. **Connect manually:**
   ```bash
   adb connect localhost:5555  # Or appropriate port
   ```

3. **Check emulator ports:**
   ```bash
   netstat -tlnp | grep 5555
   ```

## Task Execution Issues

### Tasks Timing Out

**Symptoms:**
- Tasks fail with "timeout" status
- Execution takes too long

**Solutions:**

1. **Increase timeout:**
   ```python
   task = Task(description="...", timeout=180)  # 3 minutes
   ```

2. **Simplify task description:**
   - Break into smaller steps
   - Be more specific

3. **Check device performance:**
   ```bash
   adb shell dumpsys cpuinfo
   adb shell dumpsys meminfo
   ```

4. **Enable GPU acceleration:**
   ```bash
   emulator -avd YourAVD -gpu host
   ```

### Screenshot Capture Fails

**Symptoms:**
- "Failed to capture screenshot"
- Empty or corrupted images

**Solutions:**

1. **Check screen state:**
   ```bash
   adb shell dumpsys display | grep mScreenState
   ```

2. **Wake device:**
   ```bash
   adb shell input keyevent KEYCODE_WAKEUP
   ```

3. **Grant permissions:**
   ```bash
   adb shell pm grant com.android.shell android.permission.READ_FRAME_BUFFER
   ```

4. **Check storage:**
   ```bash
   adb shell df /sdcard
   ```

### UI Hierarchy Extraction Fails

**Symptoms:**
- "Failed to get UI hierarchy"
- Empty XML response

**Solutions:**

1. **Wait for UI to stabilize:**
   ```python
   await asyncio.sleep(1)  # Wait before extracting
   ```

2. **Check UIAutomator:**
   ```bash
   adb shell uiautomator dump /sdcard/ui.xml
   adb shell cat /sdcard/ui.xml
   ```

3. **Restart UIAutomator:**
   ```bash
   adb shell am force-stop com.android.commands.uiautomator
   ```

## API Server Issues

### Server Won't Start

**Symptoms:**
- Port already in use
- Import errors

**Solutions:**

1. **Check port availability:**
   ```bash
   lsof -i :8080
   kill -9 <PID>  # If needed
   ```

2. **Install missing dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Check Python version:**
   ```bash
   python --version  # Should be 3.10+
   ```

### API Returns 500 Errors

**Solutions:**

1. **Check logs:**
   ```bash
   tail -f logs/gelab.log
   ```

2. **Enable debug mode:**
   ```bash
   export GELAB_DEBUG=true
   python -m src.api.server
   ```

3. **Verify device connectivity:**
   ```bash
   curl http://localhost:8080/api/v1/devices
   ```

### CORS Errors

**Symptoms:**
- Browser shows CORS error
- API works from curl but not browser

**Solutions:**

1. **Update CORS settings in config.yaml:**
   ```yaml
   server:
     cors:
       origins:
         - "http://localhost:3000"
         - "*"  # For development only
   ```

2. **Or via environment:**
   ```bash
   export CORS_ORIGINS="http://localhost:3000,http://your-app.com"
   ```

## Performance Issues

### Slow Screenshot Capture

**Solutions:**

1. **Reduce quality:**
   ```yaml
   devices:
     screenshot:
       quality: 70  # Instead of 90
   ```

2. **Use hardware acceleration:**
   ```bash
   emulator -gpu host -avd YourAVD
   ```

3. **Optimize resolution:**
   - Use 720x1280 instead of 1080x1920

### High Memory Usage

**Solutions:**

1. **Limit concurrent tasks:**
   ```yaml
   queue:
     max_concurrent: 3
   ```

2. **Clean up screenshots:**
   ```bash
   rm -rf /tmp/gelab_*.png
   ```

3. **Use lighter model:**
   ```yaml
   model:
     precision: float16  # Instead of float32
   ```

### Slow Task Execution

**Solutions:**

1. **Reduce step delay:**
   ```yaml
   automation:
     step_delay: 0.3  # Instead of 0.5
   ```

2. **Disable step screenshots:**
   ```yaml
   automation:
     capture_steps: false
   ```

3. **Use SSD storage** for emulator

## Docker Issues

### Container Won't Start

**Solutions:**

1. **Check logs:**
   ```bash
   docker-compose logs gelab
   ```

2. **Verify build:**
   ```bash
   docker-compose build --no-cache
   ```

3. **Check resources:**
   ```bash
   docker stats
   ```

### ADB Not Working in Container

**Solutions:**

1. **For USB devices:**
   ```yaml
   # docker-compose.yml
   services:
     gelab:
       privileged: true
       devices:
         - /dev/bus/usb:/dev/bus/usb
   ```

2. **For emulators on host:**
   ```yaml
   environment:
     - ADB_HOST=host.docker.internal
   ```

3. **For network emulators:**
   ```bash
   # On host
   adb tcpip 5555
   
   # In container config
   ADB_HOST=<host-ip>
   ```

## n8n Integration Issues

### Webhook Not Received

**Solutions:**

1. **Verify webhook URL:**
   - Must be accessible from GELab-Zero server
   - Check firewall/network settings

2. **Test manually:**
   ```bash
   curl -X POST https://your-n8n/webhook/test \
     -H "Content-Type: application/json" \
     -d '{"test": true}'
   ```

3. **Check n8n logs:**
   ```bash
   docker logs n8n
   ```

### Task Status Polling Fails

**Solutions:**

1. **Store task ID properly:**
   - Use n8n's data storage features
   - Reference: `{{ $('Create Task').item.json.task.id }}`

2. **Handle async timing:**
   - Add Wait node between create and status check
   - Use longer polling intervals

## Getting Help

If you're still stuck:

1. **Check existing issues:**
   - GitHub Issues page

2. **Collect debug info:**
   ```bash
   # System info
   uname -a
   python --version
   adb version
   
   # GELab logs
   cat logs/gelab.log
   
   # Device info
   adb devices -l
   ```

3. **Open a new issue** with:
   - Description of problem
   - Steps to reproduce
   - Error messages
   - Debug info collected above

## Common Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `Device not found` | ADB can't see device | Check USB/emulator |
| `Connection refused` | Server not running | Start API server |
| `Task timeout` | Task took too long | Increase timeout |
| `Screenshot failed` | Screen capture error | Check permissions |
| `UI dump failed` | UIAutomator issue | Restart device |
| `Permission denied` | ADB permissions | Add user to plugdev |
| `Port in use` | Port conflict | Kill existing process |

