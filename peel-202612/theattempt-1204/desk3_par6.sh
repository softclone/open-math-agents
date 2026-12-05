#!/bin/bash
# desk3_par6.sh -- 6 concurrent single-threaded C cores (the load-law shape)
cd /c/Users/user/shop4/data/theattempt-1204
F=C:/Users/user/shop4/data/peel-n11-level11-sorted.bin
rm -f par-*.log
pids=""
for i in 0 1 2 3 4 5; do
  st=$((3000000 + i*7000000))
  ./desk3_core.exe $F 11 $st 150000 count > par-$i.log 2>&1 &
  pids="$pids $!"
done
wait $pids
grep -h "sec=" par-*.log | awk '{for(i=1;i<=NF;i++){if($i ~ /^sec=/){s=substr($i,5); if(s+0>mx)mx=s+0} if($i ~ /^accepted=/){split($i,a,"="); acc+=a[2]} if($i ~ /^parents=/){split($i,a,"="); par+=a[2]} if($i ~ /^raw=/){split($i,a,"="); raw+=a[2]}}; tot+=s} END {printf "par6: total_parents=%d total_raw=%d total_accepted=%d sum_core_sec=%.1f max_wall_sec=%.1f aggregate_par_per_s=%.0f\n", par, raw, acc, tot, mx, par/mx}'
