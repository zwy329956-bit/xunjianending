#!/bin/bash
# 轮曲巡检屏 kiosk（7寸 HDMI 1024x600，开机自启全屏）
# 屏显哪个页面由 ~/kiosk_url.txt 第一行决定；改它再重启 chromium 即换页（:8011 的 /go 就是这么做的）
# 顶层永远打开 :8011 的宿主页（全屏 iframe），换内容只改 ~/kiosk_url.txt，不用重启浏览器
URL="${KIOSK_URL:-http://127.0.0.1:8011/host}"
sleep "${KIOSK_SLEEP:-4}"
# 冷启动时 X 可能停在 1024x768，先切回原生 1024x600
i=0
while [ $i -lt 15 ]; do
  xrandr --output HDMI-1 --mode 1024x600 --rotate normal >/dev/null 2>&1
  xrandr --current 2>/dev/null | grep -q 'current 1024 x 600' && break
  i=$((i+1)); sleep 1
done
xset s off; xset -dpms; xset s noblank
command -v unclutter >/dev/null && unclutter -idle 0.5 -root &
exec /usr/bin/chromium --kiosk --noerrdialogs --disable-infobars \
  --disable-session-crashed-bubble --no-first-run --no-default-browser-check \
  --password-store=basic --disable-features=TranslateUI,Translate \
  --check-for-update-interval=31536000 --user-data-dir=/home/sleeper/.config/chromium-kiosk \
  "$URL"
