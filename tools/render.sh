#!/bin/zsh
# Всички картинки за сайта на най-високо качество, около 10 минути
cd ${0:A:h}/..; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; R=render/x; mkdir -p $R; export RAD=.285
$B -b -P tools/scene.py -- 320 2000 $R can:{yabalka,yagoda,borovinka} lid:{yabalka,yagoda,borovinka}:{0,1} 2>&1 | grep -E "Error|line [0-9]"
$B -b -P tools/scene.py -- 320 1400 $R fruit:{apple,strawberry,berries,leaf} 2>&1 | grep -E "Error|line [0-9]"
$B -b -P tools/scene.py -- 320 640 $R top:{yabalka,yagoda,borovinka} 2>&1 | grep -E "Error|line [0-9]"
for f in $R/*.png; do cwebp -quiet -q 92 -m 6 -sharp_yuv -alpha_q 100 $f -o assets/img/${f:t:r}.webp; done; echo край
