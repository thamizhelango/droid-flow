# Android Emulator Setup Guide

This guide covers setting up Android emulators for optimal performance with DroidFlow AI and its GELab-Zero vision agent.

## Recommended Emulators

### 🥇 1. Genymotion Desktop (Best Overall)

**Why it's best for AI automation:**
- Cleanest, sharpest rendering
- Stable ADB connection
- Fast screen refresh
- Multiple Android versions
- Great for multi-device automation

**Installation:**

1. Download from [genymotion.com](https://www.genymotion.com/)
2. Install VirtualBox (bundled or separate)
3. Create an account and activate

**Setup:**
```bash
# After installation, devices appear in ADB automatically
adb devices
```

**Recommended Settings:**
- Resolution: 1080x1920
- RAM: 4GB
- CPU cores: 4
- OpenGL: Hardware

### 🥈 2. Android Studio Emulator (AVD)

**Why it's great:**
- Official Android emulator
- Highly stable UI hierarchy
- Accurate touch simulation
- Excellent OpenGL acceleration

**Installation:**

1. Install Android Studio
2. Open AVD Manager
3. Create a new virtual device

**Create via Command Line:**
```bash
# List available system images
sdkmanager --list | grep "system-images"

# Download a system image
sdkmanager "system-images;android-33;google_apis;x86_64"

# Create AVD
avdmanager create avd -n GELab_Test -k "system-images;android-33;google_apis;x86_64"

# Start emulator
emulator -avd GELab_Test
```

**Recommended Settings:**
```
hw.lcd.density=420
hw.lcd.height=1920
hw.lcd.width=1080
hw.gpu.enabled=yes
hw.gpu.mode=auto
```

### 🥉 3. Waydroid (Linux Only)

**Why it's fast:**
- Runs Android in a container
- Very low overhead
- Excellent for scaling
- Full ADB access

**Installation (Ubuntu):**
```bash
# Install Waydroid
sudo apt install curl ca-certificates
curl https://repo.waydro.id | sudo bash
sudo apt install waydroid

# Initialize
sudo waydroid init

# Start
waydroid session start
```

**Connect via ADB:**
```bash
adb connect 192.168.240.112:5555
```

### 4. LDPlayer

**Pros:** Lightweight, multi-instance friendly
**Cons:** Less clean rendering

**Enable ADB:**
1. Settings → Other Settings
2. Enable "Open ADB local connection"
3. Connect: `adb connect localhost:5555`

### 5. BlueStacks

**Note:** Not recommended for production AI automation due to inconsistent rendering.

**Enable ADB:**
1. Settings → Advanced
2. Enable "Android Debug Bridge (ADB)"
3. Connect: `adb connect localhost:5555`

## Configuration Best Practices

### Resolution Settings

Always use fixed resolution for consistent coordinate mapping:

| Use Case | Resolution | DPI |
|----------|------------|-----|
| Development | 720×1280 | 320 |
| Production | 1080×1920 | 420 |
| High DPI | 1440×2560 | 560 |

### GPU Acceleration

Enable hardware acceleration for better performance:

**Android Studio:**
```
hw.gpu.enabled=yes
hw.gpu.mode=host  # or 'auto'
```

**Genymotion:**
- Settings → ADB → Use custom SDK tools
- Enable OpenGL hardware acceleration

### Memory Allocation

| Device Type | RAM | Storage |
|-------------|-----|---------|
| Light apps | 2GB | 8GB |
| General use | 4GB | 16GB |
| Heavy apps | 8GB | 32GB |

## Multi-Device Setup

### Running Multiple AVDs

```bash
# Start multiple emulators
emulator -avd Device1 &
emulator -avd Device2 &
emulator -avd Device3 &

# Verify all connected
adb devices
# emulator-5554   device
# emulator-5556   device
# emulator-5558   device
```

### Genymotion Multi-Instance

1. Create multiple devices in Genymotion
2. Start them all
3. Each gets a unique ADB port

### Docker Android Emulators

```yaml
# docker-compose.yml
services:
  android-1:
    image: budtmo/docker-android:emulator_13.0
    ports:
      - "5554:5554"
      - "5555:5555"
    environment:
      - EMULATOR_DEVICE=Samsung Galaxy S10

  android-2:
    image: budtmo/docker-android:emulator_13.0
    ports:
      - "5556:5554"
      - "5557:5555"
    environment:
      - EMULATOR_DEVICE=Pixel 6
```

## Performance Optimization

### Host System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 4 cores | 8+ cores |
| RAM | 8GB | 16GB+ |
| Storage | SSD | NVMe SSD |
| GPU | Intel HD | Dedicated GPU |

### KVM Acceleration (Linux)

```bash
# Check KVM support
egrep -c '(vmx|svm)' /proc/cpuinfo
# Should return > 0

# Install KVM
sudo apt install qemu-kvm libvirt-daemon-system

# Add user to KVM group
sudo usermod -aG kvm $USER

# Verify
ls -la /dev/kvm
```

### Hyper-V Acceleration (Windows)

1. Enable Hyper-V in Windows Features
2. Enable HAXM in Android Studio SDK Manager
3. Restart computer

### Performance Tips

1. **Disable animations:**
   ```bash
   adb shell settings put global window_animation_scale 0
   adb shell settings put global transition_animation_scale 0
   adb shell settings put global animator_duration_scale 0
   ```

2. **Use snapshots:** Save emulator state for quick startup

3. **Allocate dedicated cores:** Use CPU affinity for emulators

4. **Network optimization:** Use host network mode when possible

## Troubleshooting

### Emulator Won't Start

```bash
# Check for conflicting processes
lsof -i :5554

# Clear AVD cache
rm -rf ~/.android/avd/*.avd/*.lock

# Cold boot
emulator -avd YourAVD -no-snapshot-load
```

### Slow Screen Capture

- Enable GPU acceleration
- Use lower resolution
- Update graphics drivers
- Check host CPU usage

### ADB Connection Issues

```bash
# Reset ADB
adb kill-server
adb start-server

# For network emulators
adb connect <ip>:<port>

# Check firewall
sudo ufw allow 5555
```

## Emulator Comparison Chart

| Feature | Genymotion | AVD | Waydroid | LDPlayer |
|---------|------------|-----|----------|----------|
| Render Quality | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Performance | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Multi-instance | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| AI Automation | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Setup Ease | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Free Tier | Limited | ✅ | ✅ | ✅ |

## Next Steps

- [Getting Started](getting-started.md)
- [n8n Integration](n8n-integration.md)
- [Multi-Agent Workflows](multi-agent.md)

