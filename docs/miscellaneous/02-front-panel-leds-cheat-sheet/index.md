---
icon: lucide/lightbulb
---

# Front panel LEDs cheat sheet

Common commands to manage the front panel LEDs of the server. The LEDs are set
up in the
[Operating system](../../simple-setup/03-software/02-operating-system/index.md#front-panel-leds)
page, with the
[ugreen_leds_controller](https://github.com/miskcoo/ugreen_leds_controller)
project.

In the commands below, `<led>` is the name of an LED: `power`, `netdev`, or
`disk1` to `disk4`.

## Inspect

``` bash
# Check that the kernel module is loaded and built for the current kernel
lsmod | grep led_ugreen
dkms status led-ugreen

# Find the I2C bus of the LED controller, then check that the controller
# answers at address 0x3a (replace <bus> with the number of the
# "SMBus I801 adapter")
sudo i2cdetect -l
sudo i2cdetect -y <bus>

# List the LEDs
ls /sys/class/leds

# Display the state of an LED
cat /sys/class/leds/<led>/{brightness,color,blink_type,trigger}

# Display which disk is mapped to which LED
sudo ugreen-detect-disks ata
```

## Manage the services

``` bash
# Display the status of the services
systemctl status ugreen-probe-leds ugreen-diskiomon ugreen-netdevmon@nic0 ugreen-power-led

# Display the logs of the services
journalctl --unit "ugreen-*" --since today

# Restart the services, for example after a change of /etc/ugreen-leds.conf
sudo systemctl restart ugreen-diskiomon ugreen-netdevmon@nic0 ugreen-power-led

# Stop the services, for example to control the LEDs manually
sudo systemctl stop ugreen-diskiomon ugreen-netdevmon@nic0 ugreen-power-led
```

## Change the brightness and the behavior

The settings are in `/etc/ugreen-leds.conf`. The brightness goes from `1`
(lowest) to `255` (highest); `0` turns the LED off (power LED only).

``` bash
# Display the current settings
grep -E '^(LED_INVERT|BRIGHTNESS_|CHECK_LINK_SPEED=|COLOR_)' /etc/ugreen-leds.conf

# Set the brightness of the disk, network and power LEDs (for example, 32)
sudo sed --in-place \
    --expression 's/^BRIGHTNESS_DISK_LEDS=.*/BRIGHTNESS_DISK_LEDS="32"/' \
    --expression 's/^BRIGHTNESS_NETDEV_LED=.*/BRIGHTNESS_NETDEV_LED="32"/' \
    --expression 's/^BRIGHTNESS_POWER=.*/BRIGHTNESS_POWER=32/' \
    /etc/ugreen-leds.conf

# Disk LEDs lit when idle and off on activity (1, the default), or only lit on
# activity (0, a red LED of a failed disk is then only visible on activity)
sudo sed --in-place 's/^LED_INVERT=.*/LED_INVERT=1/' /etc/ugreen-leds.conf

# Color of the network LED from the link speed (true), or always
# COLOR_NETDEV_NORMAL (false)
sudo sed --in-place 's/^CHECK_LINK_SPEED=.*/CHECK_LINK_SPEED=true/' /etc/ugreen-leds.conf

# Apply the changes
sudo systemctl restart ugreen-diskiomon ugreen-netdevmon@nic0 ugreen-power-led
```

The brightness can also be tried without changing the configuration, until the
next restart of the services:

``` bash
# Try a brightness on an LED (for example, 32)
echo 32 | sudo tee /sys/class/leds/<led>/brightness
```

## Control an LED manually

The services change the LEDs continuously: stop them first, otherwise they
overwrite the manual changes.

``` bash
# Turn an LED on (any non-zero brightness, up to 255) or off (0)
echo 255 | sudo tee /sys/class/leds/<led>/brightness
echo 0 | sudo tee /sys/class/leds/<led>/brightness

# Set the color of an LED (red, green and blue, from 0 to 255)
echo "255 0 0" | sudo tee /sys/class/leds/<led>/color

# Blink an LED (on and off durations, in milliseconds)
echo "blink 100 100" | sudo tee /sys/class/leds/<led>/blink_type

# Make an LED "breathe" (fade in and out)
echo "breath 1000 1000" | sudo tee /sys/class/leds/<led>/blink_type

# Stop blinking or breathing
echo "none" | sudo tee /sys/class/leds/<led>/blink_type

# Turn all the LEDs off
for led in /sys/class/leds/{power,netdev,disk*}; do
    echo 0 | sudo tee "$led/brightness" > /dev/null
done
```

Restart the services to go back to the automatic behavior.

## Rebuild the kernel module

DKMS rebuilds the kernel module automatically on each kernel update. If the
LEDs stop working after an update (`ugreen-probe-leds` fails with
`Module led-ugreen not found`), the headers of the new kernel are usually
missing:

``` bash
# Install the headers of the current kernel
sudo apt install --yes linux-headers-amd64

# Rebuild and install the module for the current kernel
sudo dkms autoinstall

# Load the module and restart the services
sudo systemctl restart systemd-modules-load.service
sudo systemctl restart ugreen-probe-leds ugreen-diskiomon ugreen-netdevmon@nic0 ugreen-power-led
```

??? info "Resources"

    - <https://github.com/miskcoo/ugreen_leds_controller>
