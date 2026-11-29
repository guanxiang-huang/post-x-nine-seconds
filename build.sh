# Stitch the finished clip: PIL frames + press-pack end card + tick audio.
# The clip is 1080x1920, 10 seconds, H.264 video with AAC audio, built for X.
# The make.fun referral card (transparent webm, fetched fresh this session
# and sha256-checked against https://make.fun/press/manifest.json) plays
# over the last 2.5 seconds. Our referral code goes into the card's field
# once the card settles (it rests 1.433s in, so the code appears at 8.93s),
# set in DejaVu Sans Mono Bold at 62px in ink #191419, with the blinking
# caret hidden behind a white box as the manifest's cover box describes.
set -e
set -u
set -o pipefail
cd -- "$(dirname -- "$0")"
CODE_FONT=/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf
FILTER="[0:v]boxblur=10:enable='gte(t,7.5)',eq=saturation=0.45:enable='gte(t,7.5)',format=yuv420p[base];[1:v]format=yuva420p,setpts=PTS+7.5/TB[card];[base][card]overlay=0:0:eof_action=pass,drawbox=x=208:y=1230:w=9:h=82:color=white:t=fill:enable='gte(t,8.93)',drawtext=fontfile=${CODE_FONT}:text='macxqxbm':fontsize=62:fontcolor=0x191419:x=210:y=1232:enable='gte(t,8.93)'[v]"
ffmpeg -y -v error -framerate 30 -i frames/%04d.png -i endcard-9x16.webm -i audio.wav -filter_complex "$FILTER" -map "[v]" -map 2:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 128k -t 10 -movflags +faststart nine-seconds-before-the-deadline.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,codec_name -of csv=p=0 nine-seconds-before-the-deadline.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 nine-seconds-before-the-deadline.mp4
