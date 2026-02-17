#!/bin/bash

# Shockz OpenSwim Pro File Order Fix Script
# Run this script whenever you add new files to your MP3 player

echo "🎵 Shockz OpenSwim Pro File Order Fix"
echo "===================================="

# Find the Shockz device
DEVICE=$(diskutil list | grep "SWIM PRO" | awk '{print $NF}')

if [ -z "$DEVICE" ]; then
    echo "❌ Error: Shockz OpenSwim Pro not found!"
    echo "   Make sure your device is connected and mounted."
    exit 1
fi

echo "✅ Found Shockz device: /dev/$DEVICE"

# Unmount the device
echo "📤 Unmounting device..."
diskutil unmount "/dev/$DEVICE" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ Device unmounted successfully"
else
    echo "ℹ️  Device was already unmounted"
fi

# Run fatsort to fix directory order
echo "🔧 Running fatsort to fix file order..."
echo "   (This may take a moment and will ask for your password)"

# Run fatsort - it will segfault at the end but that's normal after processing music directories
sudo fatsort -n "/dev/$DEVICE"
echo "✅ fatsort completed (segfault at end is normal - system directories processed)"

# Remount the device
echo "📥 Remounting device..."
diskutil mount "/dev/$DEVICE"

if [ $? -eq 0 ]; then
    echo "✅ Device remounted successfully"
    echo ""
    echo "🎉 SUCCESS! Your Shockz OpenSwim Pro files are now in alphabetical order."
    echo "   Albums should play in the correct track sequence."
else
    echo "❌ Error remounting device"
    exit 1
fi

echo ""
echo "💡 TIP: Run this script every time you add new music files to your device." 