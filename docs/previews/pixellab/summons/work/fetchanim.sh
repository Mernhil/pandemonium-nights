# fetchanim.sh <name> <job> <n frames incl 0>
for i in $(seq 0 $(($3-1))); do curl -s -o raw/$1_$i.png "https://api.pixellab.ai/mcp/images/$2/download?index=$i" & done; wait
