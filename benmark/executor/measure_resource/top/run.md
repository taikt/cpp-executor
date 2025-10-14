# run script
python3 ../monitor.py -o sw_result.json -d 60 -- ./../../../../../examples/build/sw
python3 ../monitor.py -o legacy_result.json -d 60 -- ./../../../../legacy_looper/build/legacy

python3 plot.py sw_result.json legacy_result.json



