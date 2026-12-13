# InkCraft Midnight Diner Demo (Mode A)

Install and preview:
  npm install
  npm run dev

Render locally (1080p studio master):
  npx remotion render Demo10s out/demo_1080p.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --audio-bitrate=320k

Native 4K:
  npx remotion render Demo10s out/demo_4k.mp4 --scale=2 --codec=h264 --crf=15 --pixel-format=yuv420p --audio-bitrate=320k
