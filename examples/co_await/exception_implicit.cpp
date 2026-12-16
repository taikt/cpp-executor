#include "EventLoop.h"
#include "Task.h"
#include <iostream>
#include <memory>
#include <thread>
#include <vector>
#include <string>
#include <cstdlib>

using namespace executor;

// Integer division by zero, or invalid memory access (segfault), does NOT produce a C++ exception 
// catchable by try/catch; it is undefined behavior or a signal (SIGFPE, SIGSEGV).
// To get a "self-thrown" exception, use standard functions like std::vector::at() 
// (throws std::out_of_range), std::stoi() (throws std::invalid_argument or std::out_of_range), 
// std::string::substr() with an invalid argument, etc.

// Function that triggers std::out_of_range via out-of-bounds access using vector.at()
int implicitOutOfRange() {
    std::cout << "[implicitOutOfRange] Prepare...\n";
    std::this_thread::sleep_for(std::chrono::milliseconds(200));
    std::vector<int> v = {1, 2, 3};
    // Do not throw explicitly; rely on .at() throwing out_of_range
    return v.at(10); // throws std::out_of_range
}

// Function that triggers std::invalid_argument via an invalid string conversion
int implicitInvalidArgument() {
    std::cout << "[implicitInvalidArgument] Prepare...\n";
    std::this_thread::sleep_for(std::chrono::milliseconds(200));
    // std::stoi throws std::invalid_argument for a non-numeric string
    int value = std::stoi("abcXYZ"); // throws std::invalid_argument
    return value;
}

// Coroutine that catches out_of_range
Task<void> demoOutOfRange(std::shared_ptr<EventLoop> looper) {
    std::cout << "[demoOutOfRange] Before awaitPost\n";
    try {
        int v = co_await looper->awaitPost(implicitOutOfRange);
        std::cout << "[demoOutOfRange] Value: " << v << "\n";
    // } catch (const std::out_of_range& ex) {
    //     std::cout << "[demoOutOfRange] Caught out_of_range: " << ex.what() << "\n";
    } catch (const std::exception& ex) {
        std::cout << "[demoOutOfRange] Other exception: " << ex.what() << "\n";
    }
    std::cout << "[demoOutOfRange] Done.\n";
}

// Coroutine that catches invalid_argument
Task<void> demoInvalidArgument(std::shared_ptr<EventLoop> looper) {
    std::cout << "[demoInvalidArgument] Before awaitPost\n";
    try {
        int v = co_await looper->awaitPost(implicitInvalidArgument);
        std::cout << "[demoInvalidArgument] Value: " << v << "\n";
    // } catch (const std::invalid_argument& ex) {
    //     std::cout << "[demoInvalidArgument] Caught invalid_argument: " << ex.what() << "\n";
    } catch (const std::exception& ex) {
        std::cout << "[demoInvalidArgument] Other exception: " << ex.what() << "\n";
    }
    std::cout << "[demoInvalidArgument] Done.\n";
}

int main() {
    auto looper = std::make_shared<EventLoop>();

    auto t1 = demoOutOfRange(looper);
    auto t2 = demoInvalidArgument(looper);

    t1.start();
    t2.start();

    std::cout << "[main] Started tasks, waiting...\n";
    std::this_thread::sleep_for(std::chrono::seconds(1));
    std::cout << "[main] Exit.\n";
    return 0;
}