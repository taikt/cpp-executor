valgrind --tool=massif --stacks=yes ./../../../../examples/build/sw
valgrind --tool=massif --stacks=yes ./../../../legacy_looper/build/legacy
python3 monitor.py legacy_massif.out.7217 sw_massif.out.7234


# CPU profiling
perf record -g ./../../../../examples/build/sw
perf record -g ./../../../legacy_looper/build/legacy
perf report

# Memory allocation profiling  
valgrind --tool=massif --detailed-freq=1 ./../../../../examples/build/sw
valgrind --tool=massif --detailed-freq=1 ./../../../legacy_looper/build/legacy

# Thread context switch
perf stat -e context-switches ./../../../../examples/build/sw
perf stat -e context-switches ./../../../legacy_looper/build/legacy