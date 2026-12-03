# fetch.sh <prefix> <job> <n>
p=$1; j=$2; n=$3
for i in $(seq 0 $((n-1))); do curl -s -o raw/${p}_c$i.png "https://api.pixellab.ai/mcp/images/$j/download?index=$i" & done; wait
