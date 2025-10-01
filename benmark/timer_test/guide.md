# build image
cmake -DENABLE_VALGRIND=ON ..
[cmake -DCMAKE_BUILD_TYPE=Release .. ] => no debug
make 

# test heap
timeout 60s valgrind --tool=massif \
    --time-unit=ms \
    --detailed-freq=50 \
    --max-snapshots=50 \
    --massif-out-file=executor.massif \
    ./executor_oneshot

timeout 60s valgrind --tool=massif \
    --time-unit=ms \
    --detailed-freq=50 \
    --max-snapshots=50 \
    --massif-out-file=legacy.massif \
    ./legacy_oneshot

python3 plot_massif.py executor.massif "Executor" legacy.massif "Legacy Looper"

## kiem tra mem leak
valgrind --tool=memcheck --leak-check=full --show-leak-kinds=all --track-origins=yes ./executor_oneshot
(ctr+c) de dung xem ket qua


## test RSS (tong bo nho)
./monitor_rss.sh ./executor_oneshot executor_rss_log.txt
./monitor_rss.sh ./legacy_oneshot legacy_rss_log.txt
python3 plot_rss.py executor_rss_log.txt "Executor" legacy_rss_log.txt "Legacy Looper"

# test cpu

# binary run
# Cấu trúc tham số mới
./executor_oneshot [timer_count] [duration_sec] [max_timeout_sec] [stress]

# Ví dụ
./executor_oneshot 100 60 40        # 100 timers, 60s, timeout 2-40s
./executor_oneshot 100 60           # 100 timers, 60s, timeout 2-30s (default)
./executor_oneshot 50 120 15 stress # 50 timers, 2min, timeout 2-15s, stress mode

./cpu_checker.sh executor ./executor_oneshot 100 60 15 stress
./cpu_checker.sh legacy ./legacy_oneshot 100 60 15 normal

./cpu_checker.sh executor ./executor_oneshot 100 60 15 stress
                        │       │                │   │  │  │
                        │       │                │   │  │  └─ STRESS mode
                        │       │                │   │  └──── max_timeout = 15s
                        │       │                │   └─────── duration = 60s quan sát
                        │       │                └─────────── 100 timers
                        │       └──────────────────────────── chương trình Executor
                        └────────────────────────────────────── framework Executor

./cpu_checker.sh legacy ./legacy_oneshot 100 60 15 normal
                        │     │              │   │  │  │
                        │     │              │   │  │  └─ NORMAL mode
                        │     │              │   │  └──── max_timeout = 15s
                        │     │              │   └─────── duration = 60s quan sát
                        │     │              └─────────── 100 timers
                        │     └────────────────────────── chương trình Legacy
                        └──────────────────────────────── framework Legacy