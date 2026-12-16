// awaitPost and awaitDelay solve two different needs:

// 1) execute asynchronous work as soon as possible (awaitPost), and
// 2) suspend the coroutine until a specific point in time without "occupying" the thread.
// Core difference
// awaitPost(f):

// Push a function/lambda into EventLoop to execute as soon as the looper is free.
// The coroutine suspends temporarily; the looper runs f, gets the result, then resumes the coroutine.
// The resume time depends on how busy the queue is, NOT on a delay you choose.
// Use for executing logic/computation/IO that is already ready.
// awaitDelay(ms):

// Create (or use) a timer via TimerManager (timerfd + epoll).
// Suspend the coroutine until the timer expires (no CPU consumption, no looper blocking).
// When the timeout fires, the looper receives the timer event and resumes the coroutine.
// Use to "wait for time": pacing, debounce, retry with backoff, periodic interval, logic timeout.
// Why is awaitDelay needed if we already have async?
// "Asynchronous" only says you do not wait by blocking a thread. It does NOT provide time semantics. 
// Practical reasons:

// - Pacing / Rate limiting: Two API calls need to be X ms apart.
// - Retry backoff: After an error, wait 500 ms then retry (without blocking the looper with sleep).
// - Timeout: Wait for another event; if it takes more than 1000 ms, exit (use co_await awaitDelay as a race branch).
// - Periodic execution: 
// Coroutine loop: process → awaitDelay(interval) → repeat (less drift than manual post + sleep).
// - Free the thread: Instead of std::this_thread::sleep_for inside the awaitPost lambda 
// (which would block the looper thread), awaitDelay separates waiting time from execution, allowing the looper 
// to run other work while the coroutine is suspended.
// - Readability: Sequential logic: step1(); wait 200 ms; step2(); clearly separates "working" and "waiting".
// - Fairness: Do not clog the queue with lambdas containing sleep; sleeping inside a lambda delays everything after it.
// - Energy/CPU: Timerfd + epoll, the kernel wakes up at the right time; busy sleeping in the looper thread 
// would hold the thread longer and block other tasks.
// - Drift control: You can take a timestamp before/after awaitDelay to compensate or adjust 
// (e.g. a fixed interval).
// - Easy to combine with cancellation: The timer can be cancelled if the coroutine is destroyed before the expiry time.


#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <memory>

using namespace executor;

class Worker {
public:
    void prepare() {
        std::cout << "[Worker::prepare] Preparing work...\n";
    }
    void finish() {
        std::cout << "[Worker::finish] Work finished.\n";
    }
};

// Coroutine: call prepare, wait for a delay, then call finish
Task<void> demo(std::shared_ptr<EventLoop> looper, std::shared_ptr<Worker> w) {
    std::cout << "[demo] Begin\n";

    // Step 1
    co_await looper->awaitPost([w] { w->prepare(); });

    // Wait 500 ms (awaitDelay returns void)
    std::cout << "[demo] Waiting 500 ms...\n";
    co_await looper->awaitDelay(500);  // 500 milliseconds

    // Step 2
    co_await looper->awaitPost([w] { w->finish(); });

    std::cout << "[demo] Done\n";
}

int main() {
    auto looper = std::make_shared<EventLoop>();
    auto worker = std::make_shared<Worker>();

    auto t = demo(looper, worker);
    t.start(); // Task is lazy, must be started

    // Wait a bit for the coroutine to finish
    std::this_thread::sleep_for(std::chrono::milliseconds(700));
    return 0;
}