#!/bin/bash
set -e
modprobe libcomposite 2>/dev/null || true
mountpoint -q /sys/kernel/config || mount -t configfs none /sys/kernel/config 2>/dev/null || true

for r in /sys/class/usb_role/*/role; do
  [ -e "$r" ] && echo device > "$r" 2>/dev/null || true
done

UDC=$(ls /sys/class/udc 2>/dev/null | head -n 1)
echo "USB UDC: ${UDC:-none}"
if [ -z "$UDC" ]; then
  exit 0
fi

G=/sys/kernel/config/usb_gadget/g1
if [ ! -d "$G" ]; then
  mkdir -p "$G"
  echo 0x1d6b > "$G/idVendor"
  echo 0x0104 > "$G/idProduct"
  echo 0x0100 > "$G/bcdDevice"
  echo 0x0200 > "$G/bcdUSB"
  mkdir -p "$G/strings/0x409"
  echo "r36s-ubuntu" > "$G/strings/0x409/serialnumber"
  echo "R36S" > "$G/strings/0x409/manufacturer"
  echo "R36S Ubuntu Debug" > "$G/strings/0x409/product"

  mkdir -p "$G/functions/ecm.usb0" 2>/dev/null || true
  mkdir -p "$G/functions/rndis.usb0" 2>/dev/null || true

  mkdir -p "$G/configs/c.1/strings/0x409"
  echo "CDC ECM" > "$G/configs/c.1/strings/0x409/configuration"
  echo 250 > "$G/configs/c.1/MaxPower"
  ln -sf "$G/functions/ecm.usb0" "$G/configs/c.1/" 2>/dev/null || true

  mkdir -p "$G/configs/c.2/strings/0x409"
  echo "RNDIS" > "$G/configs/c.2/strings/0x409/configuration"
  echo 250 > "$G/configs/c.2/MaxPower"
  ln -sf "$G/functions/rndis.usb0" "$G/configs/c.2/" 2>/dev/null || true
fi

if [ -z "$(cat "$G/UDC" 2>/dev/null)" ]; then
  echo "$UDC" > "$G/UDC"
fi

for i in $(seq 1 12); do
  if ip link show usb0 >/dev/null 2>&1; then
    ip addr replace 172.16.42.1/24 dev usb0
    ip link set usb0 up
    ip -br addr show usb0
    break
  fi
  sleep 0.5
done
exit 0
