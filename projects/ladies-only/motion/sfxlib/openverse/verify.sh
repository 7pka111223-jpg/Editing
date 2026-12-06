: > credits.tsv
while IFS='|' read role id q; do
  enc=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$q")
  for try in 1 2 3; do
    r=$(curl -s "https://api.openverse.org/v1/audio/?q=$enc&source=freesound&page_size=20" | python3 -c "
import json,sys
d=json.load(sys.stdin); m=[r for r in d.get('results',[]) if (r.get('foreign_landing_url') or '').rstrip('/').endswith('/$id')]
print('\t'.join(['$role','$id',m[0]['title'],m[0]['creator'],m[0]['license']+' '+(m[0]['license_version'] or ''),m[0]['foreign_landing_url']]) if m else ('THROTTLED' if 'throttled' in str(d.get('detail','')) else '$role\t$id\tNOT MATCHED'))")
    [ "$r" != "THROTTLED" ] && break; sleep 30; done
  echo "$r" >> credits.tsv; sleep 20
done <<'EOF'
revwhoosh|446010|Backwards Whoosh SlavicMagic
boom|535592|BOOM IMPACT 2 XHALE303
hit|369711|Hit Impact Mrguff
shutter2|213180|second camera shutter FenrirFangs
whoosh|427823|Whoosh Kinoton
tick|403001|Clock Tick KaosMakinesi
riser|561207|Riser Rizzard
deepwhoosh|351256|Deep Whoosh Kinoton
swipe|60007|Swipe Whoosh qubodup
ping|413691|Phone Notification PearceWilsonKing
EOF
echo DONE >> credits.tsv
